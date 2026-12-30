#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare GPIO IRQ to deferred work, including wake and paired GPIO states."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_gpio_keys_nubia_emulation import KeysModule, MEM, MASK, arm, signed32


class WorkModule(KeysModule):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name in ("pm_stay_awake", "pm_relax"):
            self.events.append((name, self.x(0) == MEM + 0x1000))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif name in ("mutex_lock", "mutex_unlock"):
            self.events.append((name,))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        else:
            super().service(uc, pc, size, ctx)

    def run(self, case):
        code, typ, pair, logical, primary, secondary, state, wake, suspended, irq, delay = case
        self.setup(code, typ, pair, logical, primary, secondary, state)
        bdata = MEM + 0x2048
        self.u32(MEM + 0x401c, wake)
        self.u32(bdata + 0xb8, delay)
        self.u32(bdata + 0xbc, 33)
        self.u32(bdata + 0xc0, 34)
        self.byte(bdata + 0x10a, suspended)
        self.put(self.externals["jiffies"], (1000).to_bytes(8, "little"))
        irq_result = signed32(self.invoke("gpio_keys_gpio_isr", irq, bdata))
        self.invoke("gpio_keys_gpio_work_func", bdata + 0x50)
        symbol = ("nb_key_is_need_report.stat_rec" if "nb_key_is_need_report.stat_rec"
                  in self.symbols else "nb_key_report_state")
        return irq_result, self.events[:], self.read(self.symbols[symbol], 4)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = WorkModule(args.stock), WorkModule(args.candidate)
    count = mismatches = 0
    examples = []
    for case in product((15, 115), (0, 1, 5), (False, True), (-5, 0, 1),
                        (-5, 0, 1), (-5, 0, 1), (0, 1, 2), (0, 1), (0, 1),
                        (33, 34), (0, 5)):
        left, right = stock.run(case), candidate.run(case)
        count += 1
        if left != right:
            mismatches += 1
            if len(examples) < 8:
                examples.append(dict(case=case, stock=left, candidate=right))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=count, mismatch_count=mismatches, examples=examples,
                          limitations=["Work scheduling, GPIO and input services are mocked",
                                       "Concurrent interrupts and real hardware are untested"]),
                     indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
