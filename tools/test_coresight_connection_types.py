#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare CoreSight connection lookup on simulated ARM64 structures."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM
from unicorn import arm64_const as arm

CODE, DATA, STACK, STOP = 0x100000, 0x300000, 0x400000, 0x500000
STOCK_SHA = 'cf84d331c792244f0a90775c65700726ac685650ee30120a2196b00634957f0d'


def extract(path, name):
    with path.open('rb') as stream:
        elf = ELFFile(stream)
        if elf['e_machine'] != 'EM_AARCH64' or not elf.little_endian:
            raise ValueError('Expected little-endian ARM64')
        sym = elf.get_section_by_name('.symtab').get_symbol_by_name(name)[0]
        idx, start, size = sym['st_shndx'], sym['st_value'], sym['st_size']
        if not isinstance(idx, int) or not 0 < size <= 0x1000:
            raise ValueError('Invalid function')
        for rel in elf.iter_sections():
            if rel['sh_type'] == 'SHT_RELA' and rel['sh_info'] == idx:
                if any(start <= r['r_offset'] < start + size for r in rel.iter_relocations()):
                    raise ValueError('Function has unresolved relocations')
        return elf.get_section(idx).data()[start:start + size]


def subtype_matches(kind, requested, actual):
    low = lambda n: n & 0xffffffff
    high = lambda n: (n >> 32) & 0xffffffff
    if kind in (0, 3, 4):
        return low(requested) == low(actual)
    if kind == 1:
        return high(requested) == high(actual)
    if kind == 2:
        return requested == actual
    return False


def run(code, direction, kind, subtype, connections):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for addr in (CODE, DATA, STACK, STOP):
        uc.mem_map(addr, 0x10000)
    uc.mem_write(CODE, code)
    pdata, array = DATA + 0x100, DATA + 0x200
    n = len(connections)
    uc.mem_write(pdata, struct.pack('<iiQQ', n if direction == 'input' else 0,
                                    n if direction == 'output' else 0,
                                    array if direction == 'output' else 0,
                                    array if direction == 'input' else 0))
    expected = 0
    for i, item in enumerate(connections):
        if item is None:
            if direction != 'input':
                raise ValueError('Only input connection arrays may be sparse')
            continue
        typ, sub, has_dest = item
        conn, dev = DATA + 0x400 + i * 0x80, DATA + 0x440 + i * 0x80
        uc.mem_write(array + i * 8, struct.pack('<Q', conn))
        uc.mem_write(dev, struct.pack('<QiQ', 0, typ, sub))
        if has_dest:
            uc.mem_write(conn + (0x20 if direction == 'input' else 0x10), struct.pack('<Q', dev))
        elif direction == 'input':
            raise ValueError('Input connections require a source device')
        if not expected and has_dest and typ == kind and subtype_matches(kind, subtype, sub):
            expected = dev
    for reg, value in ((arm.UC_ARM64_REG_X0, pdata), (arm.UC_ARM64_REG_X1, kind & 0xffffffff),
                       (arm.UC_ARM64_REG_X2, subtype), (arm.UC_ARM64_REG_SP, STACK + 0xfff0),
                       (arm.UC_ARM64_REG_X30, STOP)):
        uc.reg_write(reg, value)
    uc.emu_start(CODE, STOP, count=10000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError('Function did not return')
    return uc.reg_read(arm.UC_ARM64_REG_X0), expected


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate', 'output'):
        p.add_argument('--' + name, required=True, type=Path)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit('Unexpected stock module')
    rng = random.Random(61023)
    cases = 0
    for direction, symbol in (('input', 'coresight_find_input_type'),
                              ('output', 'coresight_find_output_type')):
        codes = [extract(path, symbol) for path in (a.stock, a.candidate)]
        for _ in range(1500):
            kind = rng.randrange(-1, 7)
            subtype = rng.choice((0, 1, 2, 1 << 32, (1 << 32) | 2, rng.getrandbits(64)))
            connections = []
            for i in range(rng.randrange(7)):
                if direction == 'input' and rng.randrange(5) == 0:
                    connections.append(None)
                    continue
                typ = rng.choice((kind, rng.randrange(-1, 7)))
                sub = rng.choice((subtype, subtype ^ (1 << 32), subtype ^ 1, rng.getrandbits(64)))
                connections.append((typ, sub, direction == 'input' or bool(rng.randrange(4))))
            results = [run(code, direction, kind, subtype, connections) for code in codes]
            if any(actual != expected for actual, expected in results):
                raise AssertionError(f'Lookup mismatch: {direction=} {kind=} {results=}')
            cases += 1
    report = {'stock_sha256': STOCK_SHA, 'candidate_sha256': hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              'cases': cases, 'match': True, 'scope': 'ARM64 input/output connection lookup with '
              'simulated valid device structures and sparse input arrays. No hardware is accessed.'}
    a.output.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
