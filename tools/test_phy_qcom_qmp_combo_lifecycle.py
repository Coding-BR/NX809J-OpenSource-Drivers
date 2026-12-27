#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare USB init and exit with mocked shared PHY, clocks and registers."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from unicorn import arm64_const as arm
from test_phy_qcom_qmp_combo_usb import Usb, MEM, STACK, STOP


class Lifecycle(Usb):
    def __init__(self, path, fields, operation):
        super().__init__(path, {}, 'qmp_combo_usb_' + operation,
                         ('qmp_combo_com_init', 'qmp_combo_usb_power_on'))
        self.fields = fields

    def run_lifecycle(self, count, usb_count, submode, fail, seed, busy):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x100000))
        for i in range(6):
            uc.mem_write(MEM+0x10000+i*0x10000, bytes([seed])*0x4000)
        qmp, phy, cfg = MEM+0x1000, MEM+0x2000, MEM+0x3000
        def put(addr, fmt, value):
            uc.mem_write(addr, struct.pack(fmt, value))
        f = self.fields
        put(phy+0x98, '<Q', qmp)
        for off, value in ((0, MEM+0x4000), (8, cfg), (0x10, MEM+0x80000)):
            put(qmp+off, '<Q', value)
        for i, name in enumerate(('serdes', 'tx', 'rx', 'pcs', 'tx2', 'rx2')):
            put(qmp+f[name], '<Q', MEM+0x10000+i*0x10000)
        for name, addr in (('usb_pcs', MEM+0x70000), ('pipe', MEM+0x71000),
                           ('mux', MEM+0x72000), ('ext', MEM+0x73000), ('ref', MEM+0x74000),
                           ('phy_reset', MEM+0x75000), ('common_reset', MEM+0x76000),
                           ('clks', MEM+0x77000), ('vregs', MEM+0x78000)):
            put(qmp+f[name], '<Q', addr)
        for name, value in (('nclks', 2), ('count', count), ('usb_count', usb_count),
                            ('submode', submode), ('orientation', 1)):
            put(qmp+f[name], '<I', value)
        uc.mem_write(cfg, self.cfg)
        for i, (off, data) in enumerate(self.tables):
            addr = MEM+0x90000+i*0x4000
            uc.mem_write(addr, data)
            put(cfg+off, '<Q', addr)
        self.events.clear()
        self.seen = {}
        self.now = 0
        self.fail = fail
        self.remaining_busy = busy
        self.status = MEM+0x40000+0x14
        uc.reg_write(arm.UC_ARM64_REG_X0, phy)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0x3ff0)
        uc.emu_start(self.start, STOP, count=100000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('USB lifecycle did not return')
        result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
        counts = tuple(struct.unpack('<I', uc.mem_read(qmp+f[n], 4))[0] for n in ('count', 'usb_count'))
        return result, counts, self.events.copy()


COMMON = dict(serdes=0x18, tx=0x20, rx=0x28, pcs=0x30, tx2=0x38, rx2=0x40)
STOCK = dict(COMMON, usb_pcs=0x58, pipe=0x80, mux=0x88, ext=0x90, ref=0x98,
             phy_reset=0xb8, common_reset=0xc0, clks=0xa0, nclks=0xa8, vregs=0xc8,
             count=0x100, submode=0x114, usb_count=0x118, orientation=0x1c8)
CANDIDATE = dict(COMMON, usb_pcs=0x50, pipe=0x78, mux=0x1b0, ext=0x1b8, ref=0x1c0,
                 phy_reset=0x90, common_reset=0x98, clks=0x80, nclks=0x88, vregs=0xa0,
                 count=0xd8, submode=0xec, usb_count=0xf0, orientation=0x1a0)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', type=Path, required=True)
    p.add_argument('--candidate', type=Path, required=True)
    a = p.parse_args()
    cases, failures = 0, []
    for operation in ('init', 'exit'):
        old, new = Lifecycle(a.stock, STOCK, operation), Lifecycle(a.candidate, CANDIDATE, operation)
        plans = ((None, 0), ('regulator_bulk_enable', 0), ('reset_control_assert', 0),
                 ('clk_bulk_prepare', 0), ('clk_prepare', 0), ('clk_enable', 0), (None, 100)) if operation == 'init' else ((None, 0),)
        for count in (0, 1, 2):
            for usb_count in (0, 1, 2):
                for submode in (0, 2, 4):
                    for fail, busy in plans:
                        args = count, usb_count, submode, fail, 0xa5, busy
                        cases += 1
                        x, y = old.run_lifecycle(*args), new.run_lifecycle(*args)
                        if x != y:
                            first = next((i for i, pair in enumerate(zip(x[2], y[2])) if pair[0] != pair[1]),
                                         min(len(x[2]), len(y[2])))
                            failures.append(dict(operation=operation, args=args, result=[x[:2], y[:2]],
                                lengths=[len(x[2]), len(y[2])], first_difference=first,
                                stock_event=x[2][first:first+1], candidate_event=y[2][first:first+1]))
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps(dict(stock_sha256=sha(a.stock), candidate_sha256=sha(a.candidate), cases=cases,
                          match=not failures, failure_count=len(failures), failures=failures[:10],
                          device_access=False), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
