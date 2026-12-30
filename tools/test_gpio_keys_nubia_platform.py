#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare legacy platform-data probe with mocked GPIO and input services."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_gpio_keys_nubia_probe import ProbeModule, MEM, MASK, arm


class PlatformModule(ProbeModule):
    def setup_probe(self, case):
        super().setup_probe(case)
        self.u64(self.pdev + 0xa0, MEM + 0xb800)
        self.u64(self.dev + 0x2e8, 0)
        self.u64(self.dev + 0x2f0, 0)
        pdata, buttons = MEM + 0xb800, MEM + 0xb900
        self.u64(pdata, buttons)
        self.u32(pdata + 8, case["buttons"])
        self.u32(pdata + 0x10, int(case["repeat"]))
        self.u64(pdata + 0x28, MEM + 0xf000 if case["labels"] else 0)
        for i in range(case["buttons"]):
            button = buttons + i * 0x38
            self.u32(button, 15 + i)
            self.u32(button + 4, 12 + i if case["mode"] in ("gpio", "explicit") else -1)
            self.u32(button + 8, int(case["active_low"]))
            self.u64(button + 0x10, MEM + 0xf100 + i * 0x10 if case["labels"] else 0)
            self.u32(button + 0x18, 5 if case["mode"] == "invalid_irq" else 1)
            self.u32(button + 0x1c, int(case["wakeup"]))
            self.u32(button + 0x20, case["action"])
            self.u32(button + 0x24, case["debounce"])
            self.byte(button + 0x28, int(case["can_disable"]))
            self.u32(button + 0x30, 30 + i if case["mode"] != "gpio" and
                     case["mode"] != "missing" else 0)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name == "of_get_next_child" and not self.x(0):
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif name == "devm_gpio_request_one":
            self.events.append((name, self.x(1) & 0xffffffff, self.x(2) & 0xffffffff))
            result = -16 if self.case["failure"] == "gpio" else 0
            uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        elif name == "gpiod_to_irq" and self.case["failure"] == "gpioirq":
            uc.reg_write(arm.UC_ARM64_REG_X0, -22 & MASK)
        else:
            super().service(uc, pc, size, ctx)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = PlatformModule(args.stock), PlatformModule(args.candidate)
    count = mismatches = 0
    examples = []
    for buttons, mode, active_low, labels, wakeup, can_disable, failure in product(
            (1, 2), ("gpio", "explicit", "irq", "invalid_irq", "missing"),
            (False, True), (False, True), (False, True), (False, True),
            (None, "alloc1", "alloc2", "input", "gpio", "gpioirq", "irq",
             "irq2", "action", "register")):
        case = dict(buttons=buttons, mode=mode, active_low=active_low, labels=labels,
                    wakeup=wakeup, can_disable=can_disable, failure=failure,
                    action=1 if labels else 2, debounce=5 if active_low else 0,
                    repeat=labels, software_debounce=active_low, paired=False)
        left, right = stock.run(case), candidate.run(case)
        count += 1
        if left != right:
            mismatches += 1
            if len(examples) < 8:
                examples.append(dict(case=case, stock=repr(left), candidate=repr(right)))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=count, mismatch_count=mismatches, examples=examples,
                          limitations=["Platform data and kernel services are synthetic",
                                       "Physical GPIO and platform callbacks are untested"]),
                     indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
