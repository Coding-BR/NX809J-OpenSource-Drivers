#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected Nubia GPIO key paths with mocked ARM64 kernel services."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, arm


def signed32(value):
    value &= 0xffffffff
    return value - 0x100000000 if value & 0x80000000 else value


class KeysModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("_printk", "_dev_err", "mutex_lock", "mutex_unlock"):
            pass
        elif name == "_raw_spin_lock_irqsave":
            result = 0
        elif name == "_raw_spin_unlock_irqrestore":
            pass
        elif name == "__msecs_to_jiffies":
            result = a & 0xffffffff
        elif name in ("pm_stay_awake", "pm_relax", "pm_wakeup_dev_event"):
            self.events.append((name, a == MEM + 0x1000, b & 0xffffffff))
        elif name == "mod_delayed_work_on":
            self.events.append((name, a & 0xffffffff, c == MEM + 0x2098, d))
        elif name == "mod_timer":
            self.events.append((name, a == MEM + 0x2068, b))
        elif name in ("cancel_delayed_work_sync", "timer_delete_sync"):
            self.events.append((name, a == (MEM + 0x2098 if name == "cancel_delayed_work_sync"
                                            else MEM + 0x2068)))
        elif name == "gpio_to_desc":
            number = signed32(a)
            self.events.append((name, number))
            result = MEM + 0x8000 + (number & 0xff) * 8
        elif name == "gpiod_get_raw_value":
            number = (a - MEM - 0x8000) // 8
            result = self.raw.get(number, -22)
            self.events.append((name, number, result))
        elif name == "gpiod_get_value_cansleep":
            result = self.logical
            self.events.append((name, result))
        elif name == "input_event":
            self.events.append((name, b & 0xffffffff, c & 0xffffffff, signed32(d)))
        elif name == "snprintf":
            assert self.string(c) == b"%d\n"
            data = f"{signed32(d)}\n".encode()
            if b:
                self.put(a, data[:b-1] + b"\0")
            result = len(data)
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def setup(self, code, typ, secondary, logical, primary, other, state):
        self.events = []
        self.logical = logical
        self.raw = {12: primary, 13: other}
        self.put(MEM + 0x1000, bytes(0x6000))
        self.u64(MEM + 0x1098, MEM + 0x2000)
        self.u64(MEM + 0x2000, MEM + 0x3000)
        self.u64(MEM + 0x2008, MEM + 0x5000)
        self.u32(MEM + 0x3008, 1)
        bdata = MEM + 0x2048
        self.u64(bdata, MEM + 0x4000)
        self.u64(bdata + 8, MEM + 0x5000)
        self.u64(bdata + 0x10, MEM + 0x7000)
        self.u64(bdata + 0x18, MEM + 0x4100)
        self.u64(MEM + 0x5290, MEM + 0x1000)
        self.put(MEM + 0x4100, code.to_bytes(2, "little"))
        self.u32(MEM + 0x4000, code)
        self.u32(MEM + 0x4018, typ)
        self.u32(MEM + 0x402c, 42)
        self.u32(bdata + 0xc4, 12)
        self.u32(bdata + 0xc8, 13 if secondary else -1)
        name = ("nb_key_is_need_report.stat_rec" if "nb_key_is_need_report.stat_rec"
                in self.symbols else "nb_key_report_state")
        self.u32(self.symbols[name], state)

    def report(self, case):
        self.setup(**case)
        self.invoke("gpio_keys_gpio_report_event", MEM + 0x2048)
        self.logical = 1 if self.logical == 0 else 0
        self.invoke("gpio_keys_gpio_report_event", MEM + 0x2048)
        name = ("nb_key_is_need_report.stat_rec" if "nb_key_is_need_report.stat_rec"
                in self.symbols else "nb_key_report_state")
        return self.events[:], self.read(self.symbols[name], 4)

    def status(self, case, count):
        self.setup(**case)
        self.u32(MEM + 0x3008, count)
        n = self.invoke("gpio_keys_show_GamekeyStatus", MEM + 0x1000, 0, MEM + 0x6000)
        text = self.string(MEM + 0x6000).decode()
        written = self.invoke("gpio_keys_store_GamekeyStatus", MEM + 0x1000, 0, 0, 19)
        return n, text, written, self.events[:]

    def irq(self, case, wakeup, suspended, pressed, delay, gpio):
        self.setup(**case)
        bdata = MEM + 0x2048
        self.u32(MEM + 0x401c, wakeup)
        self.u32(bdata + 0xbc, 33)
        self.u32(bdata + 0xc0, 34)
        self.u32(bdata + 0x48, delay)
        self.byte(bdata + 0x108, 0)
        self.byte(bdata + 0x109, pressed)
        self.byte(bdata + 0x10a, suspended)
        if not gpio:
            self.u64(bdata + 0x10, 0)
        self.put(self.externals["jiffies"], (1000).to_bytes(8, "little"))
        if gpio:
            results = [self.invoke("gpio_keys_gpio_isr", irq, bdata)
                       for irq in (33, 34)]
        else:
            results = [self.invoke("gpio_keys_irq_isr", 33, bdata),
                       self.invoke("gpio_keys_irq_isr", 33, bdata)]
            self.invoke("gpio_keys_irq_timer", bdata + 0x20)
        self.invoke("gpio_keys_quiesce_key", bdata)
        return results, self.events[:], self.read(bdata + 0x109, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = KeysModule(args.stock), KeysModule(args.candidate)
    cases = reports = statuses = 0
    mismatches, examples = 0, []
    def compare(case, left, right):
        nonlocal mismatches
        if left != right:
            mismatches += 1
            if len(examples) < 8:
                examples.append(dict(case=case, stock=left, candidate=right))
    for code, typ, secondary, logical, primary, other, state in product(
            (1, 15, 100), (0, 1, 3, 5), (False, True), (-5, 0, 1),
            (-5, 0, 1), (-5, 0, 1), (0, 1, 2)):
        case = dict(code=code, typ=typ, secondary=secondary, logical=logical,
                    primary=primary, other=other, state=state)
        compare(case, stock.report(case), candidate.report(case))
        reports += 1
    for code, typ, logical, other, count in product(
            (1, 15), (1, 5), (-5, 0, 1), (-5, 0, 1), (0, 1)):
        case = dict(code=code, typ=typ, secondary=True, logical=logical,
                    primary=1, other=other, state=0)
        compare({**case, "count": count}, stock.status(case, count), candidate.status(case, count))
        statuses += 1
    irqs = 0
    for typ, wakeup, suspended, pressed, delay, gpio in product(
            (0, 1, 5), (0, 1), (0, 1), (0, 1), (0, 5), (False, True)):
        case = dict(code=15, typ=typ, secondary=True, logical=1,
                    primary=0, other=1, state=0)
        params = dict(wakeup=wakeup, suspended=suspended, pressed=pressed,
                      delay=delay, gpio=gpio)
        compare({**case, **params}, stock.irq(case, **params), candidate.irq(case, **params))
        irqs += 1
    cases = reports + statuses + irqs
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          report_cases=reports, status_cases=statuses, irq_cases=irqs, cases=cases,
                          mismatch_count=mismatches, examples=examples,
                          limitations=["GPIO and input services are mocked",
                                       "Probe, concurrency, IRQ delivery and hardware are untested"]),
                     indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
