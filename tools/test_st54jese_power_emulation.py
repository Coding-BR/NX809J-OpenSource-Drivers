#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ST54J ESE power sequencing with a mocked ARM64 clock and GPIO."""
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
        if name in ("_dev_info", "_dev_err", "_printk", "_dev_warn", "_raw_spin_lock_irq", "_raw_spin_unlock_irq"):
            pass
        elif name == "ktime_get":
            result = self.now
        elif name == "usleep_range_state":
            self.events.append((name, a, b, c & 0xffffffff))
            self.now += a * 1000
        elif name == "gpio_to_desc":
            self.events.append((name, a & 0xffffffff))
            result = MEM + 0x6000 + (a & 0xff) * 8
        elif name in ("gpiod_set_raw_value", "gpiod_direction_output_raw", "gpiod_direction_input",
                      "gpiod_get_raw_value"):
            gpio = (a - MEM - 0x6000) // 8
            self.events.append((name, gpio, b & 0xffffffff if name in
                                ("gpiod_set_raw_value", "gpiod_direction_output_raw") else None))
            if name == "gpiod_set_raw_value" or name == "gpiod_direction_output_raw":
                self.gpios[gpio] = b & 1
            elif name == "gpiod_get_raw_value":
                result = self.gpios.get(gpio, 0)
        else:
            raise AssertionError(f"Unexpected power service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, case):
        mode, power_gpio, chip_gpio, flags, elapsed, operation = case
        data = MEM + 0x2000
        self.put(data, bytes(0x100))
        self.u64(data + 8, MEM + 0x4000)
        self.u32(data + 0x7c, mode)
        self.u32(data + 0x80, power_gpio)
        self.u32(data + 0x84, chip_gpio)
        self.u64(data + 0x98, (1 if chip_gpio else 0) | (2 if power_gpio else 0))
        for i in range(4):
            self.u32(data + 0x88 + i * 4, (flags >> i) & 1)
        self.now = 100000000
        for off in (0xb0, 0xb8, 0xc0):
            self.u64(data + off, self.now - elapsed if elapsed is not None else 0)
        self.gpios = {17: flags & 1, 18: (flags >> 1) & 1}
        self.events = []
        if operation == "set_on":
            result = self.invoke("st54spi_power_set", data, 1)
        elif operation == "set_off":
            result = self.invoke("st54spi_power_set", data, 0)
        else:
            result = self.invoke("st54spi_" + operation, data)
        if operation not in ("power_get",):
            result = None
        state = tuple(self.read(data + off, size) for off, size in
                      ((0x7c, 4), (0x80, 4), (0x84, 4), (0x88, 4), (0x8c, 4),
                       (0x90, 4), (0x94, 4), (0xb0, 8), (0xb8, 8), (0xc0, 8)))
        pointers = tuple(self.read(data + off, 8) for off in (8, 16))
        return result, state, pointers, self.events, self.gpios, self.now


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = PowerModule(args.stock), PowerModule(args.candidate)
    cases, differences, mismatch_count = 0, [], 0
    for case in product((-1, 0, 1), (0, 17), (0, 18), range(16),
                        (None, 500000, 5000000, 12000000),
                        ("set_on", "set_off", "power_on", "power_off", "check_tready", "power_get")):
        left, right = stock.scenario(case), candidate.scenario(case)
        cases += 1
        if left != right:
            mismatch_count += 1
            if len(differences) < 5:
                differences.append({"case": case, "stock": left, "candidate": right})
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "mismatch_count": mismatch_count, "differences": differences,
                      "limitations": ["GPIO and time are mocked", "No SPI transfers or hardware tested"]}, indent=2))
    if mismatch_count:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
