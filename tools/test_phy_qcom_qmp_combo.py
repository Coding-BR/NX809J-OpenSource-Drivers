#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare QMP mode setting and pre-MMIO initialization paths in ARM64 modules."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm
import unicorn

TEXT, RO, STUB, MEM, STACK, STOP = (n << 20 for n in range(1, 7))
SERVICES = ('regulator_bulk_enable', 'regulator_bulk_disable', 'reset_control_assert',
            'reset_control_deassert', 'clk_bulk_prepare', 'clk_bulk_enable',
            'clk_bulk_unprepare', '_dev_err')
FUNCS = ('qmp_combo_usb_set_mode', 'qmp_combo_com_init')


class Combo:
    def __init__(self, path, layout):
        self.layout = layout
        self.uc = uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        self.calls = []
        self.fail = None
        self.seen = {}
        self.stubs = {STUB + i * 4: n for i, n in enumerate(SERVICES)}
        for addr, length in ((STUB, 4096), (MEM, 0x10000), (STACK, 0x4000)):
            uc.mem_map(addr, length)
        with path.open('rb') as stream:
            elf = ELFFile(stream)
            if elf['e_machine'] != 'EM_AARCH64' or elf['e_type'] != 'ET_REL' or not elf.little_endian:
                raise ValueError('Expected a little-endian AArch64 relocatable module')
            syms = elf.get_section_by_name('.symtab')
            bases = {}
            for name, base in (('.text', TEXT), ('.rodata.str1.1', RO)):
                sec = elf.get_section_by_name(name)
                bases[elf.get_section_index(name)] = base
                uc.mem_map(base, (sec['sh_size'] + 4095) & ~4095)
                uc.mem_write(base, sec.data())
            def symbol(name):
                sym, = syms.get_symbol_by_name(name)
                return bases[sym['st_shndx']] + sym['st_value'], sym['st_size']
            self.fn = {name: symbol(name) for name in FUNCS}
            for sec in elf.iter_sections():
                if sec['sh_type'] != 'SHT_RELA' or bases.get(sec['sh_info']) != TEXT:
                    continue
                for rel in sec.iter_relocations():
                    pc = TEXT + rel['r_offset']
                    if not any(start <= pc < start + size for start, size in self.fn.values()):
                        continue
                    sym = syms.get_symbol(rel['r_info_sym'])
                    if sym.name in SERVICES:
                        target = STUB + SERVICES.index(sym.name) * 4
                    else:
                        target = bases[sym['st_shndx']] + sym['st_value'] + rel['r_addend']
                    word, = struct.unpack('<I', uc.mem_read(pc, 4))
                    kind = rel['r_info_type']
                    if kind in (282, 283):
                        word = (word & ~0x3ffffff) | (((target - pc) >> 2) & 0x3ffffff)
                    elif kind == 275:
                        delta = (target >> 12) - (pc >> 12)
                        word = (word & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                    elif kind == 277:
                        word = (word & ~0x003ffc00) | ((target & 4095) << 10)
                    else:
                        raise ValueError(f'Unsupported relocation {kind}')
                    uc.mem_write(pc, struct.pack('<I', word))
        uc.mem_write(STUB, struct.pack('<I', 0xd65f03c0) * len(SERVICES))
        uc.hook_add(UC_HOOK_CODE, self.service, begin=STUB, end=STUB + 4095)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        a, b = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(2))
        self.seen[name] = self.seen.get(name, 0) + 1
        if name != '_dev_err':
            args = (a,) if name.startswith('reset_') else (a & 0xffffffff, b)
            self.calls.append((name, *args))
        result = -5 if self.fail == (name, self.seen[name]) else 0
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def write(self, addr, fmt, value):
        self.uc.mem_write(addr, struct.pack(fmt, value))

    def read32(self, addr):
        return struct.unpack('<I', self.uc.mem_read(addr, 4))[0]

    def invoke(self, name, *args):
        uc = self.uc
        self.calls.clear()
        self.seen.clear()
        for i, value in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0 + i, value & 0xffffffffffffffff)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn[name][0], STOP, count=1000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError(f'{name} did not return before MMIO')
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff

    def mode(self, mode, submode):
        self.uc.mem_write(MEM, bytes(0x10000))
        qmp, phy = MEM + 0x1000, MEM + 0x2000
        m, sub = self.layout['mode']
        self.write(phy + 0x98, '<Q', qmp)
        self.write(qmp + sub, '<I', 77)
        ret = self.invoke(FUNCS[0], phy, mode, submode)
        return ret, self.read32(qmp + m), self.read32(qmp + sub), self.calls.copy()

    def init(self, force, count, submode, fail):
        self.uc.mem_write(MEM, bytes(0x10000))
        qmp, cfg = MEM + 0x1000, MEM + 0x2000
        layout = self.layout
        for off, value in ((0, MEM + 0x3000), (8, cfg), (layout['phy'], MEM + 0x4000),
                           (layout['common'], MEM + 0x5000), (layout['clks'], MEM + 0x6000),
                           (layout['vregs'], MEM + 0x7000)):
            self.write(qmp + off, '<Q', value)
        self.write(cfg + 0x110, '<I', 3)
        self.write(qmp + layout['nclks'], '<I', 2)
        self.write(qmp + layout['count'], '<I', count)
        self.write(qmp + layout['mode'][1], '<I', submode & 0xffffffff)
        self.fail = fail
        ret = self.invoke(FUNCS[1], qmp, force)
        return ret, self.read32(qmp + layout['count']), self.calls.copy()


STOCK = dict(mode=(0x110, 0x114), phy=0xb8, common=0xc0, clks=0xa0,
             nclks=0xa8, vregs=0xc8, count=0x100)
CANDIDATE = dict(mode=(0xe8, 0xec), phy=0x90, common=0x98, clks=0x80,
                 nclks=0x88, vregs=0xa0, count=0xd8)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', type=Path, required=True)
    p.add_argument('--candidate', type=Path, required=True)
    a = p.parse_args()
    old, new = Combo(a.stock, STOCK), Combo(a.candidate, CANDIDATE)
    cases = {'mode': 0, 'init_failure_or_refcount': 0}
    failures = []
    def check(kind, args, x, y):
        cases[kind] += 1
        if x != y:
            failures.append(dict(kind=kind, args=args, stock=x, candidate=y))
    for mode in range(21):
        for sub in (-1, 0, 1, 2, 3, 7):
            check('mode', [mode, sub], old.mode(mode, sub), new.mode(mode, sub))
    # Each path returns before the first hardware register access.
    plans = [('regulator_bulk_enable', 1), ('reset_control_assert', 1),
             ('reset_control_deassert', 1), ('reset_control_assert', 2),
             ('reset_control_deassert', 2), ('clk_bulk_prepare', 1), ('clk_bulk_enable', 1)]
    for force in (0, 1):
        for count in (0, 1, 2):
            for sub in (-1, 0, 1, 2, 3):
                for fail in plans:
                    # A skipped second reset cannot fail, so stop at clock preparation instead.
                    effective = ('clk_bulk_prepare', 1) if sub == 2 and fail in (
                        ('reset_control_assert', 2), ('reset_control_deassert', 2)) else fail
                    args = (force, count, sub, effective)
                    check('init_failure_or_refcount', args, old.init(*args), new.init(*args))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          unicorn_version=unicorn.__version__, cases=cases, match=not failures,
                          failures=failures[:10], failure_count=len(failures),
                          hardware_tested=False, device_access=False), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
