#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare eUSB2 repeater removal and tune teardown with mocked services."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_repeater_eusb2_emulation import RepeaterModule
from test_soc_fan_emulation import MEM, MASK, arm


class RemoveModule(RepeaterModule):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        if name in ("sysfs_remove_group", "device_destroy", "class_destroy",
                    "debugfs_remove", "usb_remove_repeater_dev"):
            self.events.append((name, a - MEM))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        else:
            super().service(uc, pc, size, ctx)

    def scenario(self, case):
        present, tune_present, class_present, class_dev_present, powered = case
        self.events, self.registers = [], {}
        self.regulator_index = self.regmap_index = self.status_reads = 0
        self.fail_at, self.load_result, self.ready_after = -1, 0, 1
        pdev, er, tune = (MEM + x for x in (0x1000, 0x2000, 0x4000))
        self.put(pdev, bytes(0x500))
        self.put(er, bytes(0xb8))
        self.put(tune, bytes(0x70))
        self.u64(pdev + 0xa8, er if present else 0)
        self.u64(er + 0x80, MEM + 0x9300)
        self.u64(er + 0x68, MEM + 0x7200)
        self.u64(er + 0x70, MEM + 0x7300)
        self.byte(er + 0x78, powered)
        self.u64(er + 0xb0, tune if tune_present else 0)
        self.u64(tune + 0x18, MEM + 0x9500 if class_dev_present else 0)
        self.u64(self.symbols["repeater_tune_class"], MEM + 0x9400 if class_present else 0)
        self.invoke("eusb2_repeater_remove", pdev)
        return (self.events, self.read(er + 0x78, 1), self.read(er + 0xb0, 8),
                self.read(tune + 0x18, 8), self.read(self.symbols["repeater_tune_class"], 8))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = RemoveModule(args.stock), RemoveModule(args.candidate)
    cases, mismatches, differences = 0, 0, []
    for case in product((0, 1), repeat=5):
        left, right = stock.scenario(case), candidate.scenario(case)
        cases += 1
        if left != right:
            mismatches += 1
            if len(differences) < 4:
                differences.append({"case": case, "stock": left, "candidate": right})
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "mismatch_count": mismatches, "differences": differences,
                      "limitations": ["Kernel resource removal and regulators are mocked",
                                      "No real concurrency or device removal tested"]}, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
