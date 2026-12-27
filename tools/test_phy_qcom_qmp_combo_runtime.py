#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare runtime PM paths using a simulated generic PM domain."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from unicorn import UC_HOOK_MEM_WRITE
from unicorn import arm64_const as arm
from test_phy_qcom_qmp_combo_usb import Usb, MEM, STACK, STOP


class Runtime(Usb):
    def __init__(self, path, fields, operation):
        super().__init__(path, {}, 'qmp_combo_runtime_' + operation)
        self.fields = fields
        self.flag_addr = MEM+0x6000+0x208
        self.uc.hook_add(UC_HOOK_MEM_WRITE, self.flag_write, begin=self.flag_addr, end=self.flag_addr+3)

    def flag_write(self, uc, access, addr, size, value, ctx):
        self.events.append(('genpd_flags', value))

    def run_pm(self, count, mode, aux, misc, usb_pcs, flags, seed, fail):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x100000))
        for addr in (MEM+0x10000, MEM+0x20000, MEM+0x30000, MEM+0x40000):
            uc.mem_write(addr, bytes([seed])*0x4000)
        qmp, dev, cfg = MEM+0x1000, MEM+0x2000, MEM+0x3000
        def put(addr, fmt, value):
            uc.mem_write(addr, struct.pack(fmt, value))
        f = self.fields
        put(dev+0x98, '<Q', qmp)
        put(dev+0x250, '<Q', MEM+0x6000)
        put(self.flag_addr, '<I', flags)
        put(qmp+8, '<Q', cfg)
        put(qmp+0x30, '<Q', MEM+0x10000)
        for off, addr in ((f['usb'], MEM+0x20000 if usb_pcs else 0),
                          (f['aux'], MEM+0x30000 if aux else 0),
                          (0x48, MEM+0x40000 if misc else 0),
                          (f['pipe'], MEM+0x71000), (f['mux'], MEM+0x72000),
                          (f['ext'], MEM+0x73000), (f['ref'], MEM+0x74000),
                          (f['clks'], MEM+0x78000)):
            put(qmp+off, '<Q', addr)
        put(qmp+f['count'], '<I', count)
        put(qmp+f['mode'], '<I', mode)
        put(qmp+f['nclks'], '<I', 2)
        uc.mem_write(cfg, self.cfg)
        put(cfg+0x118, '<Q', MEM+0x90000)
        uc.mem_write(MEM+0x90000, self.tables[-1][1])
        self.events.clear()
        self.seen = {}
        self.now = 0
        self.status = 0
        self.remaining_busy = 0
        self.fail = fail
        uc.reg_write(arm.UC_ARM64_REG_X0, dev)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0x3ff0)
        uc.emu_start(self.start, STOP, count=100000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Runtime PM did not return')
        result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
        flag_out, = struct.unpack('<I', uc.mem_read(self.flag_addr, 4))
        return result, flag_out, self.events.copy()


STOCK = dict(usb=0x58, aux=0x50, pipe=0x80, mux=0x88, ext=0x90, ref=0x98,
             clks=0xa0, nclks=0xa8, count=0x100, mode=0x110)
CANDIDATE = dict(usb=0x50, aux=0x1a8, pipe=0x78, mux=0x1b0, ext=0x1b8, ref=0x1c0,
                 clks=0x80, nclks=0x88, count=0xd8, mode=0xe8)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', type=Path, required=True)
    p.add_argument('--candidate', type=Path, required=True)
    a = p.parse_args()
    count, failures = 0, []
    for op in ('suspend', 'resume'):
        old, new = Runtime(a.stock, STOCK, op), Runtime(a.candidate, CANDIDATE, op)
        plans = (None,) if op == 'suspend' else (None, 'clk_bulk_prepare', 'clk_bulk_enable',
                                                  'clk_set_parent', 'clk_prepare', 'clk_enable')
        for n in (0, 1):
            for mode in (0, 5, 10):
                for aux, misc, usb in ((False, False, False), (False, True, True),
                                       (True, True, True), (True, False, False)):
                    for flags, seed in ((0, 0), (0xc, 0xa5), (0x20, 0xff)):
                        for fail in plans:
                            args = n, mode, aux, misc, usb, flags, seed, fail
                            count += 1
                            x, y = old.run_pm(*args), new.run_pm(*args)
                            if x != y:
                                first = next((i for i, pair in enumerate(zip(x[2], y[2])) if pair[0] != pair[1]),
                                             min(len(x[2]), len(y[2])))
                                failures.append(dict(operation=op, args=args, result=[x[:2], y[:2]],
                                    lengths=[len(x[2]), len(y[2])], first_difference=first,
                                    stock_event=x[2][first:first+1], candidate_event=y[2][first:first+1]))
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps(dict(stock_sha256=sha(a.stock), candidate_sha256=sha(a.candidate), cases=count,
                          match=not failures, failure_count=len(failures), failures=failures[:10],
                          scope='Mocked generic PM domain and MMIO', device_access=False), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
