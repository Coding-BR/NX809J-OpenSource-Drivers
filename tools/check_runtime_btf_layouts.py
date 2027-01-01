#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected candidate DWARF layouts with an authorized runtime kernel BTF.

Optionally reproduce split BTF on two new host-side copies. Never accesses a device.
Use the Android pahole 1.25 and llvm-objcopy in PATH for the recorded experiment.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

FLAGS_125 = ('--btf_gen_floats', '-j1', '--skip_encoding_btf_inconsistent_proto',
             '--btf_gen_optimized', '--lang_exclude=rust')


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def run(*args):
    return subprocess.check_output(args, text=True)


def layout(fmt, name, path):
    result = run('pahole', '-F', fmt, '-C', name, str(path))
    if not result.strip().startswith('struct ' + name + ' {'):
        raise ValueError('Missing or unexpected layout for ' + name)
    return result


def main(default_types=()):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--type', dest='types', action='append',
                        help='Named struct to compare; repeat for multiple types')
    parser.add_argument('--btf', type=Path, required=True)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--encode-out', type=Path,
                        help='New host directory for two split-BTF copies (pahole 1.25 only)')
    args = parser.parse_args()
    names = args.types or default_types
    if not names or any(not n.isidentifier() for n in names):
        parser.error('Provide one or more valid --type names')
    version = run('pahole', '--version').strip()
    types = {}
    for name in dict.fromkeys(names):
        device = layout('btf', name, args.btf)
        candidate = layout('dwarf', name, args.candidate)
        types[name] = {
            'match': device == candidate,
            'device_layout_sha256': hashlib.sha256(device.encode()).hexdigest(),
            'candidate_layout_sha256': hashlib.sha256(candidate.encode()).hexdigest(),
        }
    result = {
        'btf_sha256': digest(args.btf),
        'candidate_sha256': digest(args.candidate),
        'pahole_version': version,
        'types': types,
        'layouts_match': all(t['match'] for t in types.values()),
        'scope': 'Selected rendered layouts only; not complete ABI or physical validation.',
    }
    if args.encode_out:
        if version != 'v1.25':
            raise SystemExit('Split BTF reproduction requires pahole v1.25')
        sections = run('readelf', '-SW', str(args.candidate))
        if '.BTF' in sections:
            raise SystemExit('Input already contains BTF; use the unmodified linked candidate')
        args.encode_out.mkdir(parents=True, exist_ok=False)
        hashes = []
        for name in ('first', 'second'):
            dest = args.encode_out / (name + '.ko')
            shutil.copyfile(args.candidate, dest)
            subprocess.run(['pahole', '-J', *FLAGS_125, '--btf_base=' + str(args.btf),
                            str(dest)], check=True)
            sections = run('readelf', '-SW', str(dest))
            if '.BTF ' not in sections:
                raise SystemExit('Generated ELF lacks .BTF')
            raw = run('bpftool', '-B', str(args.btf), 'btf', 'dump',
                      'file', str(dest), 'format', 'raw')
            if not raw.strip():
                raise SystemExit('Empty split BTF')
            hashes.append(digest(dest))
        result['split_btf'] = {
            'copies_sha256': hashes,
            'reproducible': hashes[0] == hashes[1],
            'flags': list(FLAGS_125),
            'scope': 'Host-only split BTF encoding and parsing against supplied base; no load.',
        }
    print(json.dumps(result, indent=2))
    return 0 if result['layouts_match'] and result.get('split_btf', {}).get('reproducible', True) else 1


if __name__ == '__main__':
    raise SystemExit(main())
