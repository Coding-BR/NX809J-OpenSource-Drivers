#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touchscreen event rate accounting with a modeled 250 Hz clock."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP, TICKS, arm

MASK = (1 << 64) - 1
COUNT, TIMER = 0xab8, 0xb50
N = 19


class ZlogCheck(Touch):
    functions = ("tpd_zlog_check",)
    services = dict.fromkeys(("_printk", "jiffies_to_msecs"), 0)
    extra_data = ("tpd_cdev",)

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + i)

    def string(self, addr):
        data = bytearray()
        for i in range(256):
            c = self.uc.mem_read(addr+i, 1)[0]
            if not c:
                return bytes(data)
            data.append(c)
        raise AssertionError("Unterminated log format")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        if name == "jiffies_to_msecs":
            result = (self.x(0) * 4) & 0xffffffff
            self.events.append((name, self.x(0)))
        elif name == "_printk":
            self.events.append((name, self.string(self.x(0)), self.x(1) & 0xffffffff,
                                self.x(2) & 0xffffffff))
            result = 0
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, index, count, elapsed, now):
        uc = self.uc
        self.events = []
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(self.symbols["tpd_cdev"], struct.pack("<Q", DEVICE))
        uc.mem_write(TICKS, struct.pack("<Q", now))
        uc.mem_write(DEVICE+COUNT+8*index, struct.pack("<Q", count))
        uc.mem_write(DEVICE+TIMER+8*index, struct.pack("<Q", (now-elapsed) & MASK))
        for reg, value in ((arm.UC_ARM64_REG_X0, index), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn["tpd_zlog_check"][0], STOP, count=10000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0) & 0xffffffff, tuple(self.events), bytes(uc.mem_read(DEVICE+COUNT, 16*N))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    old, new = (ZlogCheck(path) for path in (a.stock, a.candidate))
    cases = itertools.product(range(N), (0, 1, 9, MASK),
                              (0, 1, 14999, 15000, 15001, 0x40000000),
                              (100000, 0xfffffffffffffff0))
    total, differences = 0, []
    for case in cases:
        x, y = old.run(*case), new.run(*case)
        if x != y:
            differences.append(dict(case=case, stock_return=x[0], candidate_return=y[0],
                                    stock_events=repr(x[1]), candidate_events=repr(y[1])))
        total += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=total, passed=total-len(differences), match=not differences,
                          differences=len(differences), examples=differences[:4], device_access=False,
                          scope="Valid event indices, counter and timer updates, clock calls and logs."), indent=2))
    if differences and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
