#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ST21NFC power statistics and suspend/resume with mocked services."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, arm


class PowerModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, _ = (self.x(i) for i in range(4))
        result = 0
        if name in ("_printk", "mutex_lock", "mutex_unlock"):
            pass
        elif name == "ktime_get_with_offset":
            result = 123456000000
        elif name == "gpiod_get_value":
            self.events.append((name, a - MEM, self.level))
            result = self.level
        elif name == "irq_set_irq_wake":
            self.events.append((name, a & 0xffffffff, b & 0xffffffff))
            result = self.wake_error
        elif name == "queue_work_on":
            self.events.append((name, b - MEM, c - MEM))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, case):
        op, old, active_low, level, initialized, saved, wake, self.wake_error = case
        self.level, self.events = level, []
        dev, client = MEM + 0x2000, MEM + 0x3000
        self.put(dev, bytes(0x3d8))
        self.put(client, bytes(0x400))
        self.u64(dev + 0xa8, client)
        self.u32(client + 0x3b4, 42)
        self.u64(client + 0x20 + 0x98, dev)
        self.u64(dev + 0x3c8, MEM + 0x5000)
        self.u64(dev + 0x2c8, MEM + 0x6000)
        self.u32(dev + 0x218, old)
        self.u32(dev + 0x224, saved)
        self.byte(dev + 0x204, wake)
        self.byte(dev + 0x205, wake)
        self.byte(dev + 0x3d0, active_low)
        if initialized:
            for i in range(3):
                for j in range(4):
                    self.u64(dev + 0x228 + i * 0x20 + j * 8, (i + 1) * (j + 1) * 100)
        if op == "work":
            self.invoke("st21nfc_pstate_wq", dev + 0x2d0)
            ret = None
        else:
            ret = self.invoke("st21nfc_" + op, client + 0x20) & 0xffffffff
        return (ret, bytes(self.uc.mem_read(dev + 0x204, 0x1c4)).hex(), self.events)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = PowerModule(args.stock), PowerModule(args.candidate)
    cases, mismatches, differences = 0, 0, []
    for case in product(("work", "suspend", "resume"), range(3), (0, 1), (0, 1),
                        (0, 1), (0, 1), (0, 1), (0, -5)):
        left, right = stock.scenario(case), candidate.scenario(case)
        cases += 1
        if left != right:
            mismatches += 1
            if len(differences) < 5:
                differences.append({"case": case, "stock_events": left[2],
                                    "candidate_events": right[2],
                                    "state_equal": left[1] == right[1]})
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "mismatch_count": mismatches, "differences": differences,
                      "limitations": ["Clock, GPIO and IRQ services are mocked",
                                      "No real suspend or hardware tested"]}, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
