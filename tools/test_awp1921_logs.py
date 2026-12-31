#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AWP1921 control-path diagnostic messages in ARM64 emulation."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path
import re
import struct

from test_awp1921_emulation import PumpModule, arm

CONVERSION = re.compile(rb"%(?:0[0-9]+)?[sdxX%]")


class LoggedPump(PumpModule):
    def service(self, uc, pc, size, ctx):
        if self.names[pc] == "_printk":
            fmt = self.string(self.x(0))
            if b"AWP1921/" in fmt or fmt == b"\x016%s enter":
                values, register = [], 1
                for spec in CONVERSION.findall(fmt):
                    if spec == b"%%":
                        continue
                    if register < 8:
                        value = self.x(register)
                    else:
                        sp = uc.reg_read(arm.UC_ARM64_REG_SP)
                        value, = struct.unpack("<Q", uc.mem_read(sp + 8 * (register - 8), 8))
                    register += 1
                    if spec.endswith(b"s"):
                        values.append(self.string(value) if value else None)
                    else:
                        values.append(value & 0xffffffff)
                self.logs.append((fmt, tuple(values)))
        return super().service(uc, pc, size, ctx)

    def logged(self, case):
        self.logs = []
        if case["op"] == "shutdown":
            self.invoke("awp1921_i2c_shutdown", 0)
            observed = ()
        else:
            observed = self.scenario(case)
        return observed, self.logs[:]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--worker-no-self-cancel", action="store_true")
    args = p.parse_args()
    stock, candidate = LoggedPump(args.stock), LoggedPump(args.candidate)
    base = dict(op="", status=0, failures=(), gpio=12, enabled=0, speed=24, freq=4,
                reg=2, value=0x5283, on=0)
    cases = []
    cases.append(dict(base, op="shutdown"))
    for op, reg, failures in product(("read", "write"), (0, 2, 0x14, 255),
                                    ((), (-5,), (-5,) * 6)):
        cases.append(dict(base, op=op, reg=reg, failures=failures))
    for on, enabled, gpio, failures in product((0, 1, 7), (0, 1), (-1, 0, 12),
                                              ((), (-5,) * 6)):
        cases.append(dict(base, op="enable", on=on, enabled=enabled, gpio=gpio, failures=failures))
    for op, status, failures in product(("check", "irq"), (0, 0x20, 0xffff),
                                         ((), (-5,) * 6, (2,) + (-5,) * 6,
                                          (2, 2) + (-5,) * 6)):
        cases.append(dict(base, op=op, status=status, failures=failures))
    worker_differences = 0
    for case in cases:
        a, b = stock.logged(case), candidate.logged(case)
        if (args.worker_no_self_cancel and a != b and case["op"] == "check"
                and case["status"] & 0x20 and case["gpio"] >= 0):
            observed, logs = a
            removed = [event for event in observed[1] if event[0] == "cancel_delayed_work_sync"]
            normalized = (observed[0], [event for event in observed[1]
                                      if event[0] != "cancel_delayed_work_sync"], *observed[2:])
            if removed and all(event[1] for event in removed) and (normalized, logs) == b:
                worker_differences += 1
                continue
        if a != b:
            # Keep failure output bounded even for the register dump.
            diff = next((i for i, pair in enumerate(zip(a[1], b[1])) if pair[0] != pair[1]),
                        min(len(a[1]), len(b[1])))
            raise AssertionError((case, diff, a[1][diff:diff+1], b[1][diff:diff+1],
                                  len(a[1]), len(b[1]), a[0] == b[0]))
    print(json.dumps({
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "scope": "I2C, pump enable, periodic check, IRQ and shutdown diagnostic formats and typed arguments",
        "cases": len(cases), "worker_self_cancel_differences": worker_differences, "mismatches": 0,
        "limitations": ["Kernel services and I2C are mocked",
                        "Probe, proc diagnostics, real concurrency and hardware remain unverified"]
    }, indent=2))


if __name__ == "__main__":
    main()
