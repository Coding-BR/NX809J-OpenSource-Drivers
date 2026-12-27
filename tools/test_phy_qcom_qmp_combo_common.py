#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare common PHY initialization with mocked regulators, resets and MMIO."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from unicorn import arm64_const as arm
from test_phy_qcom_qmp_combo_usb import Usb, MEM, STACK, STOP


class Common(Usb):
    def __init__(self, path, layout):
        super().__init__(path, {}, 'qmp_combo_com_init')
        self.fields = layout

    def run_common(self, force, count, submode, orientation, fail, seed=0):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x100000))
        for addr in (MEM+0x10000, MEM+0x20000):
            uc.mem_write(addr, bytes([seed])*0x4000)
        qmp, cfg = MEM+0x1000, MEM+0x3000
        def put(addr, fmt, value):
            uc.mem_write(addr, struct.pack(fmt, value))
        f = self.fields
        for off, value in ((0, MEM+0x4000), (8, cfg), (0x10, MEM+0x10000), (0x30, MEM+0x20000),
                           (f['phy'], MEM+0x5000), (f['common'], MEM+0x6000),
                           (f['clks'], MEM+0x7000), (f['vregs'], MEM+0x8000)):
            put(qmp+off, '<Q', value)
        uc.mem_write(cfg, self.cfg)
        put(cfg+0x118, '<Q', MEM+0x9000)
        uc.mem_write(MEM+0x9000, self.tables[-1][1])
        put(qmp+f['nclks'], '<I', 2)
        put(qmp+f['count'], '<I', count)
        put(qmp+f['submode'], '<I', submode & 0xffffffff)
        put(qmp+f['orientation'], '<I', orientation)
        self.events.clear()
        self.seen = {}
        self.now = 0
        self.fail = fail
        self.status = 0
        self.remaining_busy = 0
        uc.reg_write(arm.UC_ARM64_REG_X0, qmp)
        uc.reg_write(arm.UC_ARM64_REG_X1, force)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0x3ff0)
        uc.emu_start(self.start, STOP, count=100000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Common init did not return')
        result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
        count_out, = struct.unpack('<I', uc.mem_read(qmp+f['count'], 4))
        return result, count_out, self.events.copy()


STOCK = dict(phy=0xb8, common=0xc0, clks=0xa0, nclks=0xa8, vregs=0xc8,
             count=0x100, submode=0x114, orientation=0x1c8)
CANDIDATE = dict(phy=0x90, common=0x98, clks=0x80, nclks=0x88, vregs=0xa0,
                 count=0xd8, submode=0xec, orientation=0x1a0)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', required=True, type=Path)
    p.add_argument('--candidate', required=True, type=Path)
    a = p.parse_args()
    old, new = Common(a.stock, STOCK), Common(a.candidate, CANDIDATE)
    plans = (None, 'regulator_bulk_enable', ('reset_control_assert', 1),
             ('reset_control_deassert', 1), ('reset_control_assert', 2),
             ('reset_control_deassert', 2), 'clk_bulk_prepare', 'clk_bulk_enable')
    cases, failures = 0, []
    for seed in (0, 0xa5, 0xff):
        for force in (0, 1):
            for count in (0, 1, 2):
                for submode in (0, 2):
                    for orientation in (1, 2):
                        for fail in plans:
                            args = force, count, submode, orientation, fail, seed
                            cases += 1
                            x, y = old.run_common(*args), new.run_common(*args)
                            if x != y:
                                first = next((i for i, pair in enumerate(zip(x[2], y[2])) if pair[0] != pair[1]),
                                             min(len(x[2]), len(y[2])))
                                failures.append(dict(args=args, result=[x[:2], y[:2]],
                                    lengths=[len(x[2]), len(y[2])], first_difference=first,
                                    stock_event=x[2][first:first+1], candidate_event=y[2][first:first+1]))
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps(dict(stock_sha256=sha(a.stock), candidate_sha256=sha(a.candidate),
                          cases=cases, match=not failures, failure_count=len(failures),
                          failures=failures[:10], device_access=False), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
