#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare named struct layouts in two standalone Linux BTF files.

Compares sizes, member names, bit offsets, bitfield widths and normalized
member types. BTF does not encode general C alignment or function behavior.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct

KINDS = {1: 'int', 2: 'ptr', 3: 'array', 4: 'struct', 5: 'union', 6: 'enum',
         7: 'fwd', 8: 'typedef', 9: 'volatile', 10: 'const', 11: 'restrict',
         12: 'func', 13: 'proto', 14: 'var', 15: 'datasec', 16: 'float',
         17: 'decl_tag', 18: 'type_tag', 19: 'enum64'}


class BTF:
    def __init__(self, path):
        self.data = path.read_bytes()
        if self.data[:2] == b'\x9f\xeb':
            self.endian = '<'
        elif self.data[:2] == b'\xeb\x9f':
            self.endian = '>'
        else:
            raise ValueError('Not a standalone BTF file')
        magic, version, flags, hdr, toff, tlen, soff, slen = self.unpack('HBBIIIII', 0)
        if version != 1 or flags or hdr < 24 or hdr + soff + slen > len(self.data):
            raise ValueError('Invalid BTF header')
        self.strings = self.data[hdr + soff:hdr + soff + slen]
        pos, end = hdr + toff, hdr + toff + tlen
        if end > len(self.data):
            raise ValueError('Invalid BTF type section')
        self.types = {0: ('void', '', 0, ())}
        while pos < end:
            name_off, info, size = self.unpack('III', pos)
            pos += 12
            kind, vlen, flag = (info >> 24) & 31, info & 0xffff, info >> 31
            name = self.string(name_off)
            if kind not in KINDS:
                raise ValueError('Unsupported BTF kind ' + str(kind))
            payload = ()
            if kind == 1:
                payload = self.unpack('I', pos)
                pos += 4
            elif kind == 3:
                payload = self.unpack('III', pos)
                pos += 12
            elif kind in (4, 5):
                members = []
                for _ in range(vlen):
                    no, tid, off = self.unpack('III', pos)
                    pos += 12
                    members.append((self.string(no), tid, off & 0xffffff if flag else off,
                                    off >> 24 if flag else 0))
                payload = tuple(members)
            elif kind in (6, 19):
                pos += vlen * (8 if kind == 6 else 12)
            elif kind == 7:
                payload = (flag,)
            elif kind == 13:
                params = []
                for _ in range(vlen):
                    _, tid = self.unpack('II', pos)
                    pos += 8
                    params.append(tid)
                payload = tuple(params)
            elif kind in (14, 17):
                pos += 4
            elif kind == 15:
                pos += vlen * 12
            self.types[len(self.types)] = (KINDS[kind], name, size, payload)
        if pos != end:
            raise ValueError('Invalid BTF type length')

    def unpack(self, fmt, pos):
        return struct.unpack_from(self.endian + fmt, self.data, pos)

    def string(self, offset):
        if offset >= len(self.strings):
            raise ValueError('Invalid BTF string offset')
        end = self.strings.index(0, offset)
        return self.strings[offset:end].decode('utf-8', 'strict')

    def type_key(self, tid, seen=frozenset()):
        if tid in seen:
            return ('cycle',)
        kind, name, size, data = self.types[tid]
        seen = seen | {tid}
        if kind in ('typedef', 'volatile', 'const', 'restrict', 'type_tag', 'decl_tag'):
            return self.type_key(size, seen)
        if kind == 'ptr':
            return (kind, self.type_key(size, seen))
        if kind == 'array':
            return (kind, data[2], self.type_key(data[0], seen))
        if kind == 'proto':
            return (kind, self.type_key(size, seen),
                    tuple(self.type_key(t, seen) for t in data))
        if kind in ('struct', 'union'):
            if name:
                return (kind, name)
            return (kind, size, self.members_key(data, seen))
        if kind == 'int':
            return (kind, size, data[0])
        if kind == 'fwd':
            return ('union' if data[0] else 'struct', name)
        return (kind, name, size)

    def members_key(self, members, seen=frozenset()):
        return tuple((name, offset, width, self.type_key(tid, seen))
                     for name, tid, offset, width in members)

    def layouts(self, name):
        return {(size, self.members_key(data)) for kind, n, size, data in self.types.values()
                if kind == 'struct' and n == name}


def fingerprint(layout):
    return hashlib.sha256(json.dumps(layout, separators=(',', ':')).encode()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--device-btf', type=Path, required=True)
    p.add_argument('--candidate-btf', type=Path, required=True)
    p.add_argument('--type', action='append', required=True, dest='types')
    a = p.parse_args()
    device, candidate = BTF(a.device_btf), BTF(a.candidate_btf)
    results = {}
    for name in dict.fromkeys(a.types):
        dl, cl = device.layouts(name), candidate.layouts(name)
        results[name] = {
            'match': bool(dl) and bool(cl) and dl == cl,
            'device_layouts': len(dl), 'candidate_layouts': len(cl),
            'device_sizes': sorted({x[0] for x in dl}),
            'candidate_sizes': sorted({x[0] for x in cl}),
            'device_only_sha256': sorted(fingerprint(x) for x in dl - cl),
            'candidate_only_sha256': sorted(fingerprint(x) for x in cl - dl),
        }
    match = all(v['match'] for v in results.values())
    print(json.dumps({'device_btf_sha256': hashlib.sha256(device.data).hexdigest(),
                      'candidate_btf_sha256': hashlib.sha256(candidate.data).hexdigest(),
                      'types': results, 'match': match,
                      'scope': 'BTF sizes, member offsets, bitfields and normalized types. '
                               'General alignment and runtime behavior are not encoded.'}, indent=2))
    return 0 if match else 1


if __name__ == '__main__':
    raise SystemExit(main())
