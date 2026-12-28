#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected BCL thermal and IRQ paths with mocked hardware services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re

from test_soc_fan_emulation import Module, MEM, MASK, arm


class BclModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("mutex_lock", "mutex_unlock"):
            assert a == MEM + 0x2018
            if name == "mutex_lock":
                assert not self.locked
                self.locked = True
            else:
                assert self.locked
                self.locked = False
            self.events.append((name,))
        elif name in ("regmap_read", "regmap_bulk_read"):
            assert a == MEM + 0x5000 and c
            self.events.append((name, b & 0xffffffff, d if name == "regmap_bulk_read" else 1))
            result = self.case["io_result"]
            if not result:
                self.u32(c, self.case["register"])
        elif name == "regmap_write":
            assert a == MEM + 0x5000
            self.events.append((name, b & 0xffffffff, c & 0xffffffff))
            result = self.case["io_result"]
        elif name in ("disable_irq_nosync", "enable_irq", "irq_set_irq_wake"):
            self.events.append((name, a & 0xffffffff, b & 0xffffffff if name == "irq_set_irq_wake" else 0))
            if name == "irq_set_irq_wake":
                result = self.case["wake_result"]
        elif name == "thermal_zone_device_update":
            assert a == MEM + 0x1000
            self.events.append((name, b & 0xffffffff))
        elif name == "blocking_notifier_call_chain":
            self.events.append((name, b & 0xffffffff, self.read(c, 4)))
        elif name == "ipc_log_string":
            fmt = self.string(b).decode()
            args = []
            index = 2
            for spec in re.findall(r"%(?:[-+ #0]*\d*(?:\.\d+)?[a-zA-Z%])", fmt):
                if spec == "%%":
                    continue
                value = (self.x(index) if index < 8 else
                         self.read(uc.reg_read(arm.UC_ARM64_REG_SP) + (index - 8) * 8, 8))
                args.append(self.string(value).decode() if spec.endswith("s") else value & 0xffffffff)
                index += 1
            self.events.append((name, fmt, args))
        elif name == "_printk":
            self.events.append((name, self.string(a).decode()))
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack canary failed")
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, case):
        self.case, self.events, self.locked = case, [], False
        self.put(MEM, bytes(0x10000))
        tz, per, dev, desc, regmap, out = (MEM + i for i in (0x1000, 0x2000, 0x3000, 0x4000, 0x5000, 0x6000))
        self.u64(tz + 0x418, per)
        self.u32(per, case["irq"])
        self.u32(per + 4, case["mask"])
        self.u32(per + 0x10, case["last"])
        self.u32(per + 0x14, case["minimum"])
        self.byte(per + 0x48, case["enabled"])
        self.u32(per + 0x4c, case["type"])
        self.u64(per + 0xa8, tz if case["zone"] else 0)
        self.u64(per + 0xb0, dev)
        self.u64(dev + 8, regmap)
        self.put(dev + 0x10, (0x1200).to_bytes(2, "little"))
        self.byte(dev + 0x12, case["major"])
        self.byte(dev + 0x27, case["no_shift"])
        self.u64(dev + 0x18, MEM + 0x7000 if case["logging"] else 0)
        self.u64(dev + 0x760, desc)
        self.byte(desc, case["vadc"])
        for i, reg in enumerate((0x47, 0x49, 0x4a)):
            self.u32(desc + 4 + 4 * i, reg)
        self.byte(desc + 0x10, case["notify"])
        self.u32(desc + 0x14, case["base"])
        self.u32(desc + 0x18, case["base"] + 1000)
        self.put(MEM + 0x8910, b"test-task\0")
        self.u32(out, 0x12345678)
        op = case["operation"]
        if op == "trend":
            ret = self.invoke("bcl_get_trend", tz, 0, out)
        elif op == "set_lbat":
            ret = self.invoke("bcl_set_lbat", tz, 0, case["temp"])
        elif op == "read_vbat":
            ret = self.invoke("bcl_read_vbat_tz", tz, out)
        elif op == "set_adc":
            ret = self.invoke("bcl_set_adc_value", dev, case["index"], case["temp"], out)
        elif op == "write_vbat":
            trip = tz + 0x5a0 + case["index"] * 0xe8
            ret = self.invoke("bcl_write_vbat_tz", tz, trip, case["temp"])
        elif op == "irq":
            ret = self.invoke("bcl_handle_irq", 7, per)
        else:
            raise AssertionError(op)
        assert not self.locked
        return (ret & 0xffffffff, self.read(out, 4), self.read(per + 0x10, 4),
                self.read(per + 0x48, 1), list(self.events))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = BclModule(args.stock, large_sections=True), BclModule(args.candidate, large_sections=True)
    counts = {}
    def compare(operation, **fields):
        case = dict(operation=operation, irq=7, mask=1, last=0, minimum=0, enabled=0, type=5,
                    zone=1, major=3, no_shift=0, logging=0, vadc=0, base=2250,
                    io_result=0, wake_result=0, register=0, temp=0, index=0, notify=1)
        case.update(fields)
        left, right = stock.scenario(case), candidate.scenario(case)
        assert left == right, (case, left, right)
        counts[operation] = counts.get(operation, 0) + 1

    for last, logging in itertools.product((-1, 0, 1, 7), (0, 1)):
        compare("trend", last=last, logging=logging)
    for irq, enabled, temp, wake in itertools.product((0, 7), (0, 1), (0, 2000, 0x7fffffff), (0, -5)):
        compare("set_lbat", irq=irq, enabled=enabled, temp=temp, wake_result=wake)
    for major, value, io, last, logging in itertools.product(
            (1, 3, 4, 5), (0, 1, 126, 127, 128, 0x7ffe, 0x7fff), (0, -5), (0, 3800), (0, 1)):
        compare("read_vbat", major=major, register=value, io_result=io, last=last, logging=logging)
    for base, vadc, index, no_shift, temp, io, logging in itertools.product(
            (1500, 2250), (0, 1), range(3), (0, 1),
            (0, 1499, 1500, 2249, 2250, 2525, 2500 + 999, 3250, 4000, 4001),
            (0, -5), (0, 1)):
        compare("set_adc", base=base, vadc=vadc, index=index, no_shift=no_shift,
                temp=temp, io_result=io, logging=logging)
    for base, vadc, index, minimum, temp, io, notify, logging in itertools.product(
            (1500, 2250), (0, 1), range(3), (0, 2600),
            (0, 1499, 1500, 2249, 2250, 2525, 2600, 4000, 4001), (0, -5), (0, 1), (0, 1)):
        compare("write_vbat", base=base, vadc=vadc, index=index, minimum=minimum,
                temp=temp, io_result=io, notify=notify, logging=logging)
    for mask, status, zone, io, logging in itertools.product(
            (1, 2, 4), range(8), (0, 1), (0, -5), (0, 1)):
        compare("irq", mask=mask, type={1: 5, 2: 6, 4: 7}[mask], register=status,
                zone=zone, io_result=io, logging=logging)
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=sum(counts.values()), paths=counts, unexpected_differences=0,
                          limitations=["Regmap, IRQ, thermal, logging and locks are mocked",
                                       "Nested current and voltage sensors are absent in IRQ scenarios",
                                       "No probe, concurrent IRQ, physical PMIC or hardware validation"]), indent=2))


if __name__ == "__main__":
    main()
