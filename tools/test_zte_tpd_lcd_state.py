#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare LCD transition state and work scheduling in the two ARM64 modules."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP
from test_zte_tpd_dev_probe import put, redirect_local_calls

WQ = 0xb00000


class Display(Touch):
    functions = ("change_tp_state",)
    services = dict.fromkeys(("_printk", "__stack_chk_fail", "mutex_lock",
                              "mutex_unlock", "queue_work_on"), 0)
    extra_data = ("current_lcd_state", "ufp_tp_ops")
    extra_sections = ((".rodata", 0x1000000), (".codetag.alloc_tags", 0x2000000))

    def __init__(self, path):
        super().__init__(path)
        redirect_local_calls(self, path)

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        a, b, c = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        if name == "__stack_chk_fail":
            raise ValueError("Stack check failed")
        if name in ("mutex_lock", "mutex_unlock"):
            self.calls.append((name, a - DEVICE))
        elif name == "queue_work_on":
            self.calls.append((name, a & 0xffffffff, b, c - DEVICE))
        elif name != "_printk":
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, 1 if name == "queue_work_on" else 0)

    def run_case(self, previous, change, flag, gesture):
        uc = self.uc
        self.calls = []
        uc.mem_write(DEVICE, bytes(8192))
        put(uc, DEVICE + 0x4b0, "<Q", WQ)
        put(uc, self.symbols["current_lcd_state"], "<I", previous)
        ops = self.symbols["ufp_tp_ops"]
        put(uc, ops + 8, "<I", flag)
        put(uc, ops + 128, "<I", gesture)
        for reg, val in ((arm.UC_ARM64_REG_X0, change), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn["change_tp_state"][0], STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("LCD transition did not return")
        return (self.calls.copy(), bytes(uc.mem_read(self.symbols["current_lcd_state"], 4)),
                bytes(uc.mem_read(ops + 8, 4)), bytes(uc.mem_read(ops + 128, 4)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    models = [Display(path) for path in (a.stock, a.candidate)]
    count, failures = 0, []
    for case in itertools.product(range(3), range(4), (0, 1, 7), (0, 1, 7)):
        old, new = (m.run_case(*case) for m in models)
        count += 1
        if old != new:
            failures.append({"case": case, "stock_calls": old[0], "candidate_calls": new[0],
                             "stock_state": [v.hex() for v in old[1:]],
                             "candidate_state": [v.hex() for v in new[1:]]})
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": sha(a.stock), "candidate_sha256": sha(a.candidate),
                      "case_count": count, "passed": count - len(failures),
                      "match": not failures, "device_access": False, "failures": failures}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
