#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare DP power-on table writes and callback order with mocked callbacks."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_phy_qcom_qmp_combo_usb import Usb, TEXT, MEM, STACK, STOP

TABLES = ((0x58, 'qmp_v6_dp_serdes_tbl'), (0x68, 'qmp_v6_dp_tx_tbl'),
          (0x78, 'qmp_v6_dp_serdes_tbl_rbr'), (0x88, 'qmp_v6_dp_serdes_tbl_hbr'),
          (0x98, 'qmp_v6_dp_serdes_tbl_hbr2'), (0xa8, 'qmp_v6_dp_serdes_tbl_hbr3'))


class DisplayPort(Usb):
    def __init__(self, path, fields):
        super().__init__(path, {}, 'qmp_combo_dp_power_on')
        self.fields = fields
        self.callbacks = {}
        with path.open('rb') as f:
            elf = ELFFile(f)
            syms = elf.get_section_by_name('.symtab')
            for name in ('qmp_v4_configure_dp_tx', 'qmp_v4_configure_dp_phy'):
                sym, = syms.get_symbol_by_name(name)
                addr = TEXT + sym['st_value']
                self.callbacks[addr] = name
                self.uc.hook_add(UC_HOOK_CODE, self.callback, begin=addr, end=addr)
            self.dp_tables = []
            for off, name in TABLES:
                sym, = syms.get_symbol_by_name(name)
                sec = elf.get_section(sym['st_shndx'])
                data = sec.data()[sym['st_value']:sym['st_value']+sym['st_size']]
                self.dp_tables.append((off, data))

    def callback(self, uc, pc, size, ctx):
        name = self.callbacks[pc]
        self.events.append((name,))
        self.ret(-5 if self.fail else 0)

    def run_dp(self, rate, seed, fail):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x100000))
        for i in range(3):
            uc.mem_write(MEM+0x10000+i*0x10000, bytes([seed])*0x4000)
        qmp, phy, cfg = MEM+0x1000, MEM+0x2000, MEM+0x3000
        def put(addr, fmt, value):
            uc.mem_write(addr, struct.pack(fmt, value))
        put(phy+0x98, '<Q', qmp)
        put(qmp+8, '<Q', cfg)
        for key, addr in (('serdes', MEM+0x10000), ('tx', MEM+0x20000), ('tx2', MEM+0x30000)):
            put(qmp+self.fields[key], '<Q', addr)
        put(qmp+self.fields['rate'], '<I', rate)
        uc.mem_write(cfg, self.cfg)
        for i, (off, data) in enumerate(self.dp_tables):
            addr = MEM+0x90000+i*0x4000
            uc.mem_write(addr, data)
            put(cfg+off, '<Q', addr)
        for addr, name in self.callbacks.items():
            put(cfg+(0xe0 if name.endswith('_tx') else 0xd8), '<Q', addr)
        self.events.clear()
        self.seen = {}
        self.fail = fail
        self.now = 0
        self.status = 0
        self.remaining_busy = 0
        uc.reg_write(arm.UC_ARM64_REG_X0, phy)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0x3ff0)
        uc.emu_start(self.start, STOP, count=100000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('DP power-on did not return')
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.events.copy()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', type=Path, required=True)
    p.add_argument('--candidate', type=Path, required=True)
    a = p.parse_args()
    old = DisplayPort(a.stock, dict(serdes=0x60, tx=0x68, tx2=0x70, rate=0x12c))
    new = DisplayPort(a.candidate, dict(serdes=0x58, tx=0x60, tx2=0x68, rate=0x104))
    count, failures = 0, []
    for rate in (0, 1620, 2700, 5400, 8100, 9999):
        for seed in (0, 0xa5, 0xff):
            for fail in (False, True):
                count += 1
                x, y = old.run_dp(rate, seed, fail), new.run_dp(rate, seed, fail)
                if x != y:
                    first = next((i for i, pair in enumerate(zip(x[1], y[1])) if pair[0] != pair[1]),
                                 min(len(x[1]), len(y[1])))
                    failures.append(dict(rate=rate, seed=seed, fail=fail, result=[x[0], y[0]],
                        lengths=[len(x[1]), len(y[1])], first_difference=first,
                        stock_event=x[1][first:first+1], candidate_event=y[1][first:first+1]))
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps(dict(stock_sha256=sha(a.stock), candidate_sha256=sha(a.candidate), cases=count,
                          match=not failures, failure_count=len(failures), failures=failures[:10],
                          scope='DP table writes and mocked callback order', device_access=False), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
