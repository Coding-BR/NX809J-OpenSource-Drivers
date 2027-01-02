#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare BTF layouts of named types referenced by a gendwarfksyms symbol.

BTF is a layout cross-check, not a replacement for gendwarfksyms or a CRC.
Private types absent from the device kernel BTF are reported as unobserved.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re
import subprocess

REF = re.compile(r'\b[stue]#[A-Za-z_][A-Za-z_0-9]*')
KINDS = {'s': 'STRUCT', 'u': 'UNION', 'e': 'ENUM'}


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def closure(text, symbol):
    lines = dict(line.split(' ', 1) for line in text.splitlines() if ' ' in line)
    if symbol not in lines:
        raise ValueError('Symbol is absent from symtypes')
    seen, todo = set(), [symbol]
    while todo:
        key = todo.pop()
        if key in seen:
            continue
        seen.add(key)
        todo.extend(ref for ref in REF.findall(lines.get(key, '')) if ref in lines)
    return lines, seen


def load_btf(path):
    data = json.loads(subprocess.check_output(
        ['bpftool', '-j', 'btf', 'dump', 'file', str(path), 'format', 'raw'], text=True))
    return {item['id']: item for item in data['types']}


def type_ref(types, ident, seen=frozenset()):
    if not ident:
        return ('VOID',)
    if ident in seen:
        return ('CYCLE',)
    item = types.get(ident)
    if item is None:
        return ('MISSING', ident)
    kind, name = item['kind'], item.get('name', '(anon)')
    seen = seen | {ident}
    if kind in ('STRUCT', 'UNION', 'ENUM', 'ENUM64', 'FWD') and name != '(anon)':
        return (kind, name)
    if kind == 'INT':
        return (kind, item.get('size'), item.get('nr_bits'), item.get('encoding'))
    if kind == 'ARRAY':
        return (kind, item.get('nr_elems'), type_ref(types, item.get('type_id'), seen))
    if kind == 'FUNC_PROTO':
        return (kind, type_ref(types, item.get('ret_type_id'), seen),
                tuple(type_ref(types, p.get('type_id'), seen) for p in item.get('params', [])))
    if kind in ('PTR', 'CONST', 'VOLATILE', 'RESTRICT', 'TYPEDEF', 'TYPE_TAG'):
        return (kind, name if kind in ('TYPEDEF', 'TYPE_TAG') else '',
                type_ref(types, item.get('type_id'), seen))
    if kind in ('STRUCT', 'UNION'):
        return (kind, item.get('size'), tuple(
            (m.get('name'), m.get('bits_offset'), m.get('bitfield_size', 0),
             type_ref(types, m.get('type_id'), seen)) for m in item.get('members', [])))
    return (kind, name, item.get('size'))


def shape(types, item):
    if item['kind'] in ('ENUM', 'ENUM64'):
        return (item.get('size'), tuple((v.get('name'), v.get('val'))
                                        for v in item.get('values', [])))
    return (item.get('size'), tuple(
        (m.get('name'), m.get('bits_offset'), m.get('bitfield_size', 0),
         type_ref(types, m.get('type_id'))) for m in item.get('members', [])))


def index(types):
    result = collections.defaultdict(list)
    for item in types.values():
        if item['kind'] in ('STRUCT', 'UNION', 'ENUM', 'ENUM64') and item.get('name') != '(anon)':
            result[(item['kind'], item.get('name'))].append(item)
    return result


def visibility_shape(value):
    """Coarsen named tags for diagnosis only. This cannot establish ABI equality."""
    if isinstance(value, tuple):
        if len(value) == 2 and value[0] in ('FWD', 'STRUCT', 'UNION'):
            return ('NAMED_TAG', value[1])
        return tuple(visibility_shape(x) for x in value)
    return value


def layout_shape(value, kind):
    if kind in ('ENUM', 'ENUM64'):
        return value
    return (value[0], tuple(member[:3] for member in value[1]))


def describe_difference(ref, kind, candidate_shapes, device_shapes):
    c, d = sorted(candidate_shapes, key=repr), sorted(device_shapes, key=repr)
    layout_equal = ({layout_shape(x, kind) for x in c}
                    == {layout_shape(x, kind) for x in d})
    visibility_only = (layout_equal and {visibility_shape(x) for x in c}
                       == {visibility_shape(x) for x in d})
    result = dict(type=ref, layout_equal=layout_equal,
                  reference_visibility_only=visibility_only,
                  candidate_sizes=sorted({x[0] for x in c}),
                  device_sizes=sorted({x[0] for x in d}))
    if len(c) == len(d) == 1 and kind not in ('ENUM', 'ENUM64'):
        cm, dm = c[0][1], d[0][1]
        result['member_differences'] = [
            dict(index=i, candidate=cm[i] if i < len(cm) else None,
                 device=dm[i] if i < len(dm) else None)
            for i in range(max(len(cm), len(dm)))
            if i >= len(cm) or i >= len(dm) or cm[i] != dm[i]]
    else:
        result.update(candidate_shapes=c, device_shapes=d)
    return result


def compare(lines, reachable, candidate, device):
    ci, di = index(candidate), index(device)
    matches, different, unobserved, ambiguous, no_candidate = [], [], [], [], []
    for ref in sorted(reachable):
        if len(ref) < 3 or ref[0] not in KINDS or ref[1] != '#':
            continue
        if 'byte_size(' not in lines[ref]:
            continue
        name, kind = ref[2:], KINDS[ref[0]]
        cs = ci.get((kind, name), [])
        ds = di.get((kind, name), [])
        if not cs:
            no_candidate.append(ref)
            continue
        if not ds:
            unobserved.append(ref)
            continue
        cshapes = {shape(candidate, c) for c in cs}
        dshapes = {shape(device, d) for d in ds}
        if len(cshapes) > 1 or len(dshapes) > 1:
            ambiguous.append(dict(type=ref, candidate_variants=len(cshapes),
                                  device_variants=len(dshapes),
                                  any_matching=bool(cshapes & dshapes)))
        if cshapes & dshapes:
            matches.append(ref)
        else:
            different.append(describe_difference(ref, kind, cshapes, dshapes))
    return dict(matching=matches, different=different, device_unobserved=unobserved,
                candidate_unobserved=no_candidate, ambiguous=ambiguous)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('symtypes', 'candidate-btf', 'device-btf', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--symbol', required=True)
    a = p.parse_args()
    lines, reachable = closure(a.symtypes.read_text(), a.symbol)
    result = compare(lines, reachable, load_btf(a.candidate_btf), load_btf(a.device_btf))
    result.update(symbol=a.symbol, reachable_references=len(reachable),
                  input_sha256={k: digest(getattr(a, k)) for k in
                                ('symtypes', 'candidate_btf', 'device_btf')},
                  scope='Named BTF type shapes only. Missing private types and DWARF versioning rules '
                        'prevent a complete CRC or ABI conclusion.')
    a.output.write_text(json.dumps(result, indent=2) + '\n')
    print({k: len(result[k]) for k in ('matching', 'different', 'device_unobserved',
                                       'candidate_unobserved', 'ambiguous')})


if __name__ == '__main__':
    main()
