#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare suspend/resume paths with synthetic IRQ and input services."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_gpio_keys_nubia_emulation import KeysModule, MEM, MASK, arm, signed32


class PowerModule(KeysModule):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b = self.x(0), self.x(1)
        result = 0
        if name in ("_dev_err", "_dev_warn"):
            self.events.append((name,))
        elif name in ("mutex_lock", "mutex_unlock"):
            self.events.append((name, a == MEM + 0x51f8))
        elif name == "irq_get_irq_data":
            irq = a & 0xffffffff
            assert 40 <= irq < 43
            self.events.append((name, irq))
            result = MEM + 0xa000 + (irq - 40) * 0x40
        elif name in ("irq_set_irq_wake", "irq_set_irq_type"):
            irq, value = a & 0xffffffff, b & 0xffffffff
            assert 40 <= irq < 43
            self.events.append((name, irq, value))
            if self.failure == (name, irq, value):
                result = -5
            elif name == "irq_set_irq_wake":
                flags = MEM + 0xa020 + (irq - 40) * 0x40
                self.byte(flags + 1, (self.read(flags + 1, 1) & ~0x40) | (0x40 if value else 0))
        elif name == "input_event":
            self.events.append((name, *(self.x(i) & 0xffffffff for i in (1, 2, 3))))
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, case):
        count, wake_mask, triggers, may_wake, users, gpio_mask, self.failure = case
        self.put(MEM + 0x1000, bytes(0xa000))
        self.events = []
        self.logical = 1
        self.raw = {12 + i: i % 2 for i in range(3)}
        state_symbol = ("nb_key_is_need_report.stat_rec" if "nb_key_is_need_report.stat_rec"
                        in self.symbols else "nb_key_report_state")
        self.u32(self.symbols[state_symbol], 0)
        self.u64(MEM + 0x1098, MEM + 0x2000)
        self.byte(MEM + 0x110c, int(may_wake))
        self.u64(MEM + 0x1148, MEM + 0xb000 if may_wake else 0)
        self.u64(MEM + 0x2000, MEM + 0x3000)
        self.u64(MEM + 0x2008, MEM + 0x5000)
        self.u64(MEM + 0x52c8, MEM + 0x2000)
        self.u64(MEM + 0x5290, MEM + 0x1000)
        self.u32(MEM + 0x3008, count)
        self.u32(MEM + 0x5228, users)
        for i in range(count):
            bdata = MEM + 0x2048 + i * 0x110
            button = MEM + 0x4000 + i * 0x40
            irqdata = MEM + 0xa000 + i * 0x40
            self.u64(bdata, button)
            self.u64(bdata + 8, MEM + 0x5000)
            self.u64(bdata + 0x10, MEM + 0x7000 + i * 0x100 if gpio_mask & (1 << i) else 0)
            self.u64(bdata + 0x18, MEM + 0x4800 + i * 8)
            self.put(MEM + 0x4800 + i * 8, (15 + i).to_bytes(2, "little"))
            self.u32(button + 0x18, 5 if i == 0 else 1)
            self.u32(button + 0x1c, (wake_mask >> i) & 1)
            self.u32(bdata + 0xbc, 40 + i)
            self.u32(bdata + 0xc4, 12 + i)
            self.u32(bdata + 0xc8, 12 + i)
            self.u32(bdata + 0x100, triggers[i])
            self.u64(irqdata + 0x10, irqdata + 0x20)
        def state():
            return tuple((self.read(MEM + 0x2048 + i * 0x110 + 0x10a, 1),
                          self.read(MEM + 0xa021 + i * 0x40, 1)) for i in range(count))
        suspend = signed32(self.invoke("gpio_keys_suspend", MEM + 0x1000))
        after_suspend = state()
        suspend_events = self.events[:]
        self.events = []
        resume = signed32(self.invoke("gpio_keys_resume", MEM + 0x1000)) if suspend == 0 else None
        return (suspend, after_suspend, suspend_events, resume, state(), self.events[:],
                self.read(self.symbols[state_symbol], 4))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = PowerModule(args.stock), PowerModule(args.candidate)
    failures = [None]
    for irq in range(40, 43):
        failures.extend([("irq_set_irq_wake", irq, 1),
                         ("irq_set_irq_type", irq, 1),
                         ("irq_set_irq_type", irq, 2),
                         ("irq_set_irq_type", irq, 3),
                         ("irq_set_irq_wake", irq, 0)])
    cases = mismatches = 0
    examples = []
    for count, mask, triggers, may_wake, users, gpio, failure in product(
            range(4), range(8), ((0, 0, 0), (1, 2, 3), (3, 1, 0)),
            (False, True), (0, 1), (0, 5, 7), failures):
        case = (count, mask, triggers, may_wake, users, gpio, failure)
        left, right = stock.run(case), candidate.run(case)
        cases += 1
        if left != right:
            mismatches += 1
            if len(examples) < 8:
                examples.append(dict(case=case, stock=left, candidate=right))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=cases, mismatch_count=mismatches, examples=examples,
                          limitations=["IRQ and input services are mocked",
                                       "Platform callbacks, concurrent IRQs and physical wakeup are untested"]),
                     indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
