#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touchscreen log initialization and work lifecycle in ARM64."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP, TICKS, arm

BUF = 0xb00000
MASK = (1 << 64) - 1


class Work(Touch):
    functions = ("tpd_zlog_init", "zlog_register_work", "zlog_register_work_deinit")
    services = dict.fromkeys(("_printk", "tpd_zlog_register",
                              "cancel_delayed_work_sync", "vfree"), 0)
    extra_data = ("tpd_cdev",)

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0+i)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        result = 0
        if name != "_printk":
            self.events.append((name, self.x(0)))
            if name == "cancel_delayed_work_sync":
                result = 1
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run_work(self, name, present, registered, buffer, now, fill):
        uc = self.uc
        self.events = []
        uc.mem_write(DEVICE, bytes([fill])*0x2000)
        uc.mem_write(self.symbols["tpd_cdev"], struct.pack("<Q", DEVICE if present else 0))
        uc.mem_write(TICKS, struct.pack("<Q", now))
        uc.mem_write(DEVICE+0xbf0, bytes([registered]))
        uc.mem_write(DEVICE+0xbe8, struct.pack("<Q", BUF if buffer else 0))
        for reg, value in ((arm.UC_ARM64_REG_X0, DEVICE+0xa50),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[name][0], STOP, count=10000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return tuple(self.events), bytes(uc.mem_read(DEVICE, 0x2000))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    old, new = (Work(path) for path in (a.stock, a.candidate))
    total, failed, examples = 0, 0, []
    counts = {}
    for name in Work.functions:
        counts[name] = 0
        for present, registered, buffer, now, fill in itertools.product(
                (True,), (0, 1), (False, True), (0, 100000, MASK), (0, 0xa5)):
            case = (name, present, registered, buffer, now, fill)
            x, y = old.run_work(*case), new.run_work(*case)
            total += 1
            counts[name] += 1
            if x != y:
                failed += 1
                if len(examples) < 4:
                    examples.append(dict(case=case, stock_events=x[0], candidate_events=y[0],
                        offsets=[i for i,(v,w) in enumerate(zip(x[1],y[1])) if v != w][:12]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=total, passed=total-failed, match=not failed, cases=counts,
                          examples=examples, device_access=False,
                          scope="Initialization, registration work and cancellation with modeled services."), indent=2))
    if failed and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
