#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected Goodix GPIO and regulator paths with mocked services."""
import argparse
from itertools import product
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK
from unicorn import arm64_const as arm


class Goodix(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name == "_printk":
            pass
        elif name == "gpio_to_desc":
            self.events.append((name, a & 0xffffffff))
            result = MEM + 0x3000 + (a & 0xff) * 8
        elif name == "gpiod_to_irq":
            self.events.append((name, a))
            result = self.irq_result
        elif name == "gpiod_set_raw_value":
            self.events.append((name, a, b & 0xffffffff))
        elif name == "usleep_range_state":
            self.events.append((name, a, b, c))
        elif name == "__const_udelay":
            self.events.append((name, a))
        elif name == "regulator_is_enabled":
            self.events.append((name, a))
            result = self.enabled
        elif name in ("regulator_enable", "regulator_disable"):
            self.events.append((name, a))
            result = self.reg_result
        else:
            raise AssertionError("Unexpected service: " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, name, present, gpio, setting, result):
        dev = MEM + 0x1000
        self.put(dev, bytes(0x200))
        self.u32(dev + 0x3c, gpio)
        self.u32(dev + 0x40, gpio)
        self.u64(dev + 0x98, MEM + 0x5000 if present != "error" else MASK - 4)
        self.events = []
        self.enabled, self.reg_result, self.irq_result = setting, result, result
        ptr = dev if present else 0
        args = (ptr, setting) if name == "gf_hw_reset" else (ptr,)
        value = self.invoke(name, *args) & 0xffffffff
        return value, self.events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = Goodix(args.stock), Goodix(args.candidate)
    count = 0
    for name, present, gpio, setting, result in product(
        ("gf_irq_num", "gf_hw_reset", "gf_power_on", "gf_power_off"),
        (False, True, "error"), (-1, 0, 17), (0, 1, 3), (0, -5, 42)
    ):
        if present == "error" and name in ("gf_irq_num", "gf_hw_reset"):
            continue
        case = (name, present, gpio, setting, result)
        a, b = stock.scenario(*case), candidate.scenario(*case)
        assert a == b, (case, a, b)
        count += 1
    print(json.dumps({"status": "SELECTED_SIMULATION_MATCH", "cases": count,
                      "hardware_tested": False}, indent=2))


if __name__ == "__main__":
    main()
