#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected Goodix device-tree setup paths with mocked kernel services."""
import argparse
from itertools import product
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK
from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm


class ParseProbe(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        addr = self.symbols["zte_goodix_pinctrl_init"]
        self.uc.hook_add(UC_HOOK_CODE, self.init_pinctrl, begin=addr, end=addr)

    def init_pinctrl(self, uc, pc, size, ctx):
        self.events.append(("zte_goodix_pinctrl_init", self.x(0) == MEM + 0x1000))
        uc.reg_write(arm.UC_ARM64_REG_X0, (-5 if self.failure == "init" else 0) & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name in ("_printk", "_dev_err"):
            pass
        elif name == "pinctrl_select_state":
            self.events.append((name, a == MEM + 0x4000, b == MEM + 0x4100))
            result = -5 if self.failure == "select" else 0
        elif name == "usleep_range_state":
            self.events.append((name, a, b, c))
        elif name == "devm_regulator_get":
            self.events.append((name, a == MEM + 0x2010, self.string(b).decode()))
            result = MASK - 4 if self.failure == "reg_get" else MEM + 0x5000
        elif name == "regulator_enable":
            self.events.append((name, a == MEM + 0x5000))
            result = -5 if self.failure == "reg_enable" else 0
        elif name == "of_get_named_gpio":
            prop = self.string(b).decode()
            self.events.append((name, a == MEM + 0x2300, prop, c))
            reset = prop == "fp-gpio-reset"
            failed = self.failure == ("reset_gpio" if reset else "irq_gpio")
            result = -1 if failed else self.gpio + (0 if reset else 1)
        elif name == "devm_gpio_request":
            label = self.string(c).decode()
            self.events.append((name, a == MEM + 0x2010, b & 0xffffffff, label))
            result = -5 if self.failure == ("reset_request" if label == "goodix_reset" else "irq_request") else 0
        elif name == "gpio_to_desc":
            self.events.append((name, a & 0xffffffff))
            result = MEM + 0x6000
        elif name == "gpiod_direction_input":
            self.events.append((name, a == MEM + 0x6000))
            result = -5 if self.failure == "direction" else 0
        elif name == "zlog_client_record":
            self.events.append((name, a == MEM + 0x7000, self.string(b).decode()))
        elif name == "zlog_client_notify":
            self.events.append((name, a == MEM + 0x7000, b & 0xffffffff))
        else:
            raise AssertionError("Unexpected service: " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, failure, zlog, gpio):
        dev, pdev = MEM + 0x1000, MEM + 0x2000
        self.put(dev, bytes(272))
        self.put(pdev, bytes(0x400))
        self.u64(dev + 0x18, pdev)
        self.u64(pdev + 0x2f8, MEM + 0x2300)
        self.u64(dev + 0x80, 0 if failure == "no_pinctrl" else MEM + 0x4000)
        state = 0 if failure == "no_state" else MASK - 21 if failure == "bad_state" else MEM + 0x4100
        self.u64(dev + 0x90, state)
        self.u64(dev + 0x78, MEM + 0x7000 if zlog else 0)
        self.failure, self.gpio, self.events = failure, gpio, []
        result = self.invoke("gf_parse_dts", dev) & 0xffffffff
        return (result, self.read(dev + 0x3c, 4), self.read(dev + 0x40, 4),
                self.read(dev + 0x98, 8), self.events[:])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = ParseProbe(a.stock), ParseProbe(a.candidate)
    failures = ("none", "init", "no_pinctrl", "no_state", "bad_state", "select",
                "reg_get", "reg_enable", "reset_gpio", "reset_request",
                "irq_gpio", "irq_request", "direction")
    count, differences = 0, []
    for case in product(failures, (False, True), (0, 17)):
        left, right = stock.scenario(*case), candidate.scenario(*case)
        count += 1
        if left != right:
            differences.append({"case": case, "stock": left, "candidate": right})
    print(json.dumps({"status": "SELECTED_SIMULATION_MATCH" if not differences else "DIFFERENCES",
                      "cases": count, "difference_count": len(differences),
                      "first_differences": differences[:8], "hardware_tested": False}, indent=2))


if __name__ == "__main__":
    main()
