#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Run edge-release code on ARM64 with simulated input and mutex services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

TEXT, BSS, STACK, STOP = 0x100000, 0x200000, 0x300000, 0x400000
STUB, RODATA, DEVICE, INPUT = 0x500000, 0x600000, 0x700000, 0x800000
STRIDE, SLOTS = 136, 10


def load(path):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    stubs = {}
    with path.open('rb') as stream:
        elf = ELFFile(stream)
        if elf['e_machine'] != 'EM_AARCH64' or not elf.little_endian or elf['e_type'] != 'ET_REL':
            raise ValueError('Expected little-endian ARM64 kernel module')
        syms = elf.get_section_by_name('.symtab')

        def unique(name):
            symbol, = syms.get_symbol_by_name(name)
            return symbol

        fn = unique('edge_long_press_up')
        start = fn['st_value']
        code = bytearray(elf.get_section(fn['st_shndx']).data()[start:start + fn['st_size']])
        for rs in elf.iter_sections():
            if rs['sh_type'] != 'SHT_RELA' or rs['sh_info'] != fn['st_shndx']:
                continue
            for rel in rs.iter_relocations():
                off = rel['r_offset'] - start
                if not 0 <= off < len(code):
                    continue
                sym = syms.get_symbol(rel['r_info_sym'])
                kind = rel['r_info_type']
                word, = struct.unpack_from('<I', code, off)
                loc = TEXT + start + off
                if kind == 283 and sym['st_shndx'] == 'SHN_UNDEF':
                    target = STUB + 4 * len(stubs)
                    stubs[target] = sym.name
                    word = (word & ~0x3ffffff) | (((target - loc) >> 2) & 0x3ffffff)
                else:
                    section = elf.get_section(sym['st_shndx']).name
                    target = {'.bss': BSS, '.rodata.str1.1': RODATA}[section]
                    target += sym['st_value'] + rel['r_addend']
                    if kind == 275:
                        page = (target >> 12) - (loc >> 12)
                        word = (word & ~0x60ffffe0) | ((page & 3) << 29) | (((page >> 2) & 0x7ffff) << 5)
                    elif kind in (277, 278, 286):
                        shift = 3 if kind == 286 else 0
                        if target % (1 << shift):
                            raise ValueError('Unaligned load')
                        word = (word & ~0x003ffc00) | (((target & 4095) >> shift) << 10)
                    else:
                        raise ValueError(f'Unsupported relocation {kind}')
                struct.pack_into('<I', code, off, word)
        points, device = unique('point_report_info'), unique('tpd_cdev')
        bss = elf.get_section_by_name('.bss')
        if points['st_size'] != SLOTS * STRIDE or any(
                s['st_shndx'] != elf.get_section_index('.bss') for s in (points, device)):
            raise ValueError('Unexpected point layout')
        uc.mem_map(BSS, (bss['sh_size'] + 4095) & ~4095)
        uc.mem_write(BSS + device['st_value'], struct.pack('<Q', DEVICE))
        uc.mem_map(TEXT, (start + len(code) + 4095) & ~4095)
        uc.mem_write(TEXT + start, bytes(code))
        uc.mem_map(STACK, 0x2000)
        uc.mem_map(STUB, 4096)
        uc.mem_write(STUB, struct.pack('<I', 0xd65f03c0) * len(stubs))
        base = BSS + points['st_value']

    calls = []

    def service(cpu, pc, size, ctx):
        name = stubs[pc]
        n = {'input_event': 4, 'input_mt_report_slot_state': 3, 'mutex_lock': 1,
             'mutex_unlock': 1, '_printk': 0}[name]
        args = [cpu.reg_read(arm.UC_ARM64_REG_X0 + i) & (0xffffffff if i else 0xffffffffffffffff)
                for i in range(n)]
        if name != '_printk':
            calls.append((name, *args))
        cpu.reg_write(arm.UC_ARM64_REG_X0, 0)

    uc.hook_add(UC_HOOK_CODE, service, begin=STUB, end=STUB + 4095)

    def run(slot, active, other, flag):
        calls.clear()
        state = bytearray(STRIDE * SLOTS)
        for i in range(SLOTS):
            struct.pack_into('<II', state, i * STRIDE, 12 + i, 34 + i)
        state[slot * STRIDE + 0x54] = active
        if other is not None:
            state[other * STRIDE + flag] = 1
        uc.mem_write(base, bytes(state))
        uc.reg_write(arm.UC_ARM64_REG_X0, INPUT)
        uc.reg_write(arm.UC_ARM64_REG_X1, slot)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x1ff0)
        uc.emu_start(TEXT + start, STOP, count=500)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Did not return')
        state[slot * STRIDE + 0x54] = 0
        return calls.copy(), uc.mem_read(base, len(state)) == state

    return run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = load(args.stock), load(args.candidate)
    failures = []
    count = 0
    for slot in range(SLOTS):
        cases = [(False, None, None), (True, None, None)]
        cases += [(True, other, flag) for other in range(SLOTS) if other != slot for flag in (0x53, 0x54)]
        for active, other, flag in cases:
            count += 1
            expected = []
            if active:
                expected = [('mutex_lock', DEVICE + 0xc90), ('input_event', INPUT, 3, 47, slot),
                            ('input_mt_report_slot_state', INPUT, 0, 0)]
                if other is None:
                    expected.append(('input_event', INPUT, 1, 330, 0))
                expected += [('input_event', INPUT, 0, 0, 0), ('mutex_unlock', DEVICE + 0xc90)]
            a, b = (fn(slot, active, other, flag) for fn in (stock, candidate))
            if a != (expected, True) or a != b:
                failures.append(dict(slot=slot, active=active, other=other, flag=flag,
                                     expected=expected, stock=a, candidate=b))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          inactive=SLOTS, last_finger=SLOTS, simultaneous=count-2*SLOTS,
                          device_access=False, failures=failures), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
