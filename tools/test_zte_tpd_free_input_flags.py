#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare input release with shared gesture flags and modeled input services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, STACK, STOP, arm

TCM, INPUT = 0xb00000, 0xb01000
MASK = (1 << 64) - 1


class FreeInput(Touch):
    functions = ("syna_dev_free_input_events",)
    extra_data = ("ufp_tp_ops",)
    services = dict.fromkeys(("mutex_lock", "mutex_unlock", "input_event",
                              "input_mt_report_slot_state", "tpd_touch_release", "one_key_report",
                              "report_ufp_uevent", "_printk", "__stack_chk_fail"), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(TCM, 0x2000)

    def x(self, n):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + n)

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        if name in ("mutex_lock", "mutex_unlock"):
            assert a == TCM + 632
            self.events.append((name,))
        elif name == "input_event":
            assert a == INPUT
            self.events.append((name, b & 0xffffffff, c & 0xffffffff, d & 0xffffffff))
        elif name == "input_mt_report_slot_state":
            assert a == INPUT
            self.events.append((name, b & 0xffffffff, c & 0xffffffff))
        elif name == "tpd_touch_release":
            assert a == INPUT
            self.events.append((name, b & 0xffffffff))
        elif name == "one_key_report":
            self.events.append((name, *(v & 0xffffffff for v in (a, b, c, d))))
        elif name == "report_ufp_uevent":
            self.events.append((name, a & 0xffffffff))
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def run(self, flags, present):
        uc, ops = self.uc, self.symbols["ufp_tp_ops"]
        self.events = []
        uc.mem_write(TCM, bytes(0x2000))
        uc.mem_write(TCM + 944, struct.pack("<Q", INPUT if present else 0))
        uc.mem_write(ops, bytes(0xa8))
        uc.mem_write(ops + 0xa0, bytes(flags))
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, value in ((arm.UC_ARM64_REG_X0, TCM), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn["syna_dev_free_input_events"][0], STOP, count=10000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return tuple(self.events), bytes(uc.mem_read(ops + 0xa0, 3))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    args = p.parse_args()
    old, new = (FreeInput(path) for path in (args.stock, args.candidate))
    cases = differences = marked = 0
    for flags, present in itertools.product(((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0),
                                              (0, 0, 1), (2, 0, 1)), (False, True)):
        x, y = old.run(flags, present), new.run(flags, present)
        differences += x != y
        marked += bool(present and (flags[0] or flags[1]) and x[1][2] == 1)
        cases += 1
    assert marked
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=cases, case_count=cases, passed=cases-differences, match=differences == 0, differences=differences, marked=marked, device_access=False,
                          limitations=["Input events, locking and notifications are modeled."]), indent=2))
    if differences and not args.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
