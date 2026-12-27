#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare USB power-on using mocked clocks and register access."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

TEXT, RO, STUB, MEM, STACK, STOP = (n << 20 for n in range(1, 7))
SERVICES = ('clk_set_parent', 'clk_prepare', 'clk_enable', 'clk_unprepare',
            'clk_disable', '_dev_err', 'ktime_get', 'usleep_range_state',
            'regulator_bulk_enable', 'regulator_bulk_disable', 'reset_control_assert',
            'reset_control_deassert', 'clk_bulk_prepare', 'clk_bulk_enable', 'clk_bulk_unprepare',
            'clk_bulk_disable', 'mutex_lock', 'mutex_unlock')
TABLES = ((0x8, 'sm8850_usb3_serdes_tbl'), (0x18, 'sm8850_usb3_tx_tbl'),
          (0x28, 'sm8850_usb3_rx_tbl'), (0x38, 'sm8850_usb3_pcs_tbl'),
          (0x48, 'sm8850_usb3_pcs_usb_tbl'), (0x118, 'qmp_v6_usb3phy_regs_layout'))


class Usb:
    def __init__(self, path, layout, function="qmp_combo_usb_power_on", dependencies=()):
        self.layout = layout
        self.uc = uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        self.events = []
        self.fail = None
        for addr, size in ((STUB, 4096), (MEM, 0x100000), (STACK, 0x4000)):
            uc.mem_map(addr, size)
        with path.open('rb') as f:
            elf = ELFFile(f)
            if elf['e_machine'] != 'EM_AARCH64' or elf['e_type'] != 'ET_REL':
                raise ValueError('Expected AArch64 module')
            syms = elf.get_section_by_name('.symtab')
            bases = {}
            for name, addr in (('.text', TEXT), ('.rodata.str1.1', RO)):
                sec = elf.get_section_by_name(name)
                bases[elf.get_section_index(name)] = addr
                uc.mem_map(addr, (sec['sh_size'] + 4095) & ~4095)
                uc.mem_write(addr, sec.data())
            def symbol(name):
                sym, = syms.get_symbol_by_name(name)
                return sym
            def data(name):
                sym = symbol(name)
                sec = elf.get_section(sym['st_shndx'])
                return sec.data()[sym['st_value']:sym['st_value']+sym['st_size']]
            func = symbol(function)
            self.start = TEXT + func['st_value']
            ranges = [func, *(symbol(n) for n in dependencies)]
            self.cfg = data('sm8850_usb3dpphy_cfg')
            self.tables = [(off, data(name)) for off, name in TABLES]
            for name, handler in (('readl', self.read), ('writel', self.write)):
                addr = TEXT + symbol(name)['st_value']
                uc.hook_add(UC_HOOK_CODE, handler, begin=addr, end=addr)
            for sec in elf.iter_sections():
                if sec['sh_type'] != 'SHT_RELA' or bases.get(sec['sh_info']) != TEXT:
                    continue
                for r in sec.iter_relocations():
                    if not any(fn['st_value'] <= r['r_offset'] < fn['st_value']+fn['st_size'] for fn in ranges):
                        continue
                    sym = syms.get_symbol(r['r_info_sym'])
                    if sym.name in SERVICES:
                        target = STUB + 4*SERVICES.index(sym.name)
                    else:
                        target = bases[sym['st_shndx']] + sym['st_value'] + r['r_addend']
                    pc = TEXT + r['r_offset']
                    word, = struct.unpack('<I', uc.mem_read(pc, 4))
                    kind = r['r_info_type']
                    if kind in (282, 283):
                        word = (word & ~0x3ffffff) | (((target-pc) >> 2) & 0x3ffffff)
                    elif kind == 275:
                        d = (target >> 12) - (pc >> 12)
                        word = (word & ~0x60ffffe0) | ((d & 3) << 29) | (((d >> 2) & 0x7ffff) << 5)
                    elif kind == 277:
                        word = (word & ~0x003ffc00) | ((target & 4095) << 10)
                    else:
                        raise ValueError(f'Unsupported relocation {kind}')
                    uc.mem_write(pc, struct.pack('<I', word))
        uc.mem_write(STUB, struct.pack('<I', 0xd65f03c0)*len(SERVICES))
        uc.hook_add(UC_HOOK_CODE, self.service, begin=STUB, end=STUB+4095)

    def ret(self, value=0):
        self.uc.reg_write(arm.UC_ARM64_REG_X0, value & 0xffffffffffffffff)
        self.uc.reg_write(arm.UC_ARM64_REG_PC, self.uc.reg_read(arm.UC_ARM64_REG_X30))

    def read(self, uc, pc, size, ctx):
        addr = uc.reg_read(arm.UC_ARM64_REG_X0)
        value, = struct.unpack('<I', uc.mem_read(addr, 4))
        if addr == self.status:
            value &= ~(1 << 6)
            if self.remaining_busy:
                value |= 1 << 6
                self.remaining_busy -= 1
        self.events.append(('read', addr, value))
        self.ret(value)

    def write(self, uc, pc, size, ctx):
        value = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
        addr = uc.reg_read(arm.UC_ARM64_REG_X1)
        uc.mem_write(addr, struct.pack('<I', value))
        self.events.append(('write', addr, value))
        self.ret()

    def service(self, uc, pc, size, ctx):
        name = SERVICES[(pc-STUB)//4]
        args = tuple(uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(2))
        if name in ('mutex_lock', 'mutex_unlock'):
            self.events.append((name,))
        elif name not in ('_dev_err', 'ktime_get'):
            self.events.append((name, *args) if name in ('clk_set_parent', 'usleep_range_state',
                'regulator_bulk_enable', 'regulator_bulk_disable', 'clk_bulk_prepare',
                'clk_bulk_enable', 'clk_bulk_unprepare') else (name, args[0]))
        self.seen[name] = self.seen.get(name, 0) + 1
        if name == 'ktime_get':
            self.now += 1_000_000
            self.ret(self.now)
        else:
            self.ret(-5 if self.fail in (name, (name, self.seen[name])) else 0)

    def run(self, delay, usb_pcs, fail, busy, seed=0):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x100000))
        for i in range(6):
            uc.mem_write(MEM+0x10000+i*0x10000, bytes([seed])*0x4000)
        qmp, phy, cfg = MEM+0x1000, MEM+0x2000, MEM+0x3000
        def put(addr, fmt, value):
            uc.mem_write(addr, struct.pack(fmt, value))
        put(phy+0x98, '<Q', qmp)
        put(qmp, '<Q', MEM+0x4000)
        put(qmp+8, '<Q', cfg)
        for key, off in self.layout.items():
            if key == 'usb_pcs' and not usb_pcs:
                continue
            put(qmp+off, '<Q', MEM+0x10000 + list(self.layout).index(key)*0x10000)
        uc.mem_write(cfg, self.cfg)
        put(cfg+0x120, '<B', int(delay))
        for i, (off, data) in enumerate(self.tables):
            addr = MEM+0x90000+i*0x4000
            uc.mem_write(addr, data)
            put(cfg+off, '<Q', addr)
        self.events.clear()
        self.fail = fail
        self.now = 0
        self.seen = {}
        self.remaining_busy = busy
        self.status = MEM+0x10000+list(self.layout).index('pcs')*0x10000+0x14
        uc.reg_write(arm.UC_ARM64_REG_X0, phy)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0x3ff0)
        uc.emu_start(self.start, STOP, count=100000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('USB power-on did not return')
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.events.copy()


# Register blocks and clocks use the same simulated addresses in both images.
STOCK = dict(serdes=0x18, tx=0x20, rx=0x28, pcs=0x30, tx2=0x38, rx2=0x40,
             usb_pcs=0x58, pipe=0x80, mux=0x88, ext=0x90, ref=0x98)
CANDIDATE = dict(serdes=0x18, tx=0x20, rx=0x28, pcs=0x30, tx2=0x38, rx2=0x40,
                 usb_pcs=0x50, pipe=0x78, mux=0x1b0, ext=0x1b8, ref=0x1c0)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', required=True, type=Path)
    p.add_argument('--candidate', required=True, type=Path)
    a = p.parse_args()
    old, new = Usb(a.stock, STOCK), Usb(a.candidate, CANDIDATE)
    failures, count = [], 0
    for seed in (0, 0xa5, 0xff):
        for delay in (False, True):
            for usb in (False, True):
                for fail in (None, 'clk_set_parent', 'clk_prepare', 'clk_enable'):
                    for busy in (0, 2, 100):
                        count += 1
                        x, y = old.run(delay, usb, fail, busy, seed), new.run(delay, usb, fail, busy, seed)
                        if x != y:
                            first = next((i for i, pair in enumerate(zip(x[1], y[1])) if pair[0] != pair[1]),
                                         min(len(x[1]), len(y[1])))
                            failures.append(dict(seed=seed, delay=delay, usb_pcs=usb, fail=fail, busy=busy,
                                return_values=[x[0], y[0]], lengths=[len(x[1]), len(y[1])],
                                first_difference=first, stock_event=x[1][first:first+1],
                                candidate_event=y[1][first:first+1]))
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps(dict(stock_sha256=sha(a.stock), candidate_sha256=sha(a.candidate),
                          cases=count, match=not failures, failure_count=len(failures), failures=failures[:10], device_access=False), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
