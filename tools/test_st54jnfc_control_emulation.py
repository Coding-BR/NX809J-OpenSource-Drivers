#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ST21NFC file control paths using mocked IRQ, GPIO and time services."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path
import struct

from test_soc_fan_emulation import Module, MEM, STUB, MASK, arm


class ControlModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("_printk", "mutex_lock", "mutex_unlock", "_raw_spin_lock_irqsave",
                    "_raw_spin_unlock_irqrestore", "__check_object_size"):
            pass
        elif name == "gpiod_get_value":
            result = self.level
            self.events.append((name, result))
        elif name == "gpiod_set_value":
            self.events.append((name, a - MEM, b & 0xffffffff))
        elif name in ("gpiod_direction_input", "gpiod_direction_output"):
            self.events.append((name, a - MEM, b & 0xffffffff if name.endswith("output") else None))
            if name.endswith("output"):
                result = self.fail.get(name, 0)
        elif name in ("msleep", "usleep_range_state"):
            self.events.append((name, a, b if name == "usleep_range_state" else 0))
        elif name in ("enable_irq", "disable_irq_nosync", "irq_set_irq_type", "irq_set_irq_wake"):
            self.events.append((name, a & 0xffffffff,
                                b & 0xffffffff if name.startswith("irq_set") else None))
            result = self.fail.get(name, 0)
        elif name == "devm_free_irq":
            self.events.append((name, b & 0xffffffff, c - MEM))
        elif name == "devm_request_threaded_irq":
            handler = next((key for key, value in self.symbols.items() if value == c), hex(c))
            flags = self.x(4)
            data = self.x(6)
            self.events.append((name, b & 0xffffffff, handler, flags, data - MEM))
            result = self.fail.get(name, 0)
        elif name == "pm_wakeup_ws_event":
            self.events.append((name, a - MEM, b & 0xffffffff))
        elif name == "__wake_up":
            self.events.append((name, a - MEM, b & 0xffffffff))
        elif name == "memset":
            self.put(a, bytes([b & 255]) * c)
            result = a
        elif name == "__arch_copy_from_user":
            self.put(a, bytes(uc.mem_read(b, c)))
        elif name == "test_spi_callback":
            self.events.append((name, a & 0xffffffff, b - MEM))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def setup(self, case):
        opened, attached, enabled, level, clk, mode, failure, callback = case
        self.events = []
        self.level = level
        self.fail = {failure: -5} if failure else {}
        self.dev, self.client, self.file = MEM + 0x2000, MEM + 0x3000, MEM + 0x4000
        self.put(self.dev, bytes(0x3d8))
        self.put(self.client, bytes(0x400))
        self.put(self.file, bytes(0x100))
        self.u64(self.file + 0x20, self.dev + 0xb0)
        self.u64(self.dev + 0xa8, self.client)
        self.u32(self.client + 0x3b4, 42)
        self.byte(self.dev + 0x204, enabled)
        self.byte(self.dev + 0x210, attached)
        self.byte(self.dev + 0x211, opened)
        self.u64(self.dev + 0x208, MEM + 0x6000)
        self.u64(self.dev + 0x3b0, MEM + 0x5000)
        self.u64(self.dev + 0x3b8, MEM + 0x5100)
        self.u64(self.dev + 0x3c0, MEM + 0x5200 if clk else 0)
        self.u32(self.dev + 0x3d4, mode)
        cb = self.symbols["st21nfc_st54spi_cb"]
        cb_data = self.symbols["st21nfc_st54spi_data"]
        self.u64(cb, STUB + 0x7f00 if callback else 0)
        self.u64(cb_data, MEM + 0x6100)
        self.names[STUB + 0x7f00] = "test_spi_callback"
        self.put(STUB + 0x7f00, struct.pack("<I", 0xd65f03c0))
        self.put(STUB + 0x7efc, struct.pack("<I", 0x0791ffac))

    def scenario(self, case, operation):
        self.setup(case)
        if operation == "open":
            ret = self.invoke("st21nfc_dev_open", 0, self.file)
        elif operation == "release":
            ret = self.invoke("st21nfc_release", 0, self.file)
        elif operation == "poll":
            ret = self.invoke("st21nfc_poll", self.file, 0)
        elif operation == "irq":
            ret = self.invoke("st21nfc_dev_irq_handler", 42, self.dev)
        elif isinstance(operation, str) and operation.startswith("spi"):
            value = {"spi0": 0, "spi1": 1, "spi_negative": 0xffffffff, "spi_invalid": 0}[operation]
            self.u32(MEM + 0x7000, value)
            arg = 0x8000000000 if operation == "spi_invalid" else MEM + 0x7000
            ret = self.invoke("st21nfc_dev_ioctl", self.file, 0x4004ea09, arg)
        else:
            ret = self.invoke("st21nfc_dev_ioctl", self.file, operation, MEM + 0x7000)
        state = tuple(self.read(self.dev + off, n) for off, n in
                      ((0x204, 1), (0x205, 1), (0x210, 1), (0x211, 1),
                       (0x21c, 4), (0x3d4, 4)))
        return ret & 0xffffffff, state, self.events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = ControlModule(args.stock), ControlModule(args.candidate)
    operations = ("open", "release", "poll", "irq", 0x8004ea01, 0x8004ea02, 0xea02,
                  0x8004ea03, 0xea03, 0x8004ea05, 0xea05, 0x8004ea07, 0xea07,
                  0x8004ea08, 0xea08, 0x1234, 0xea77, "spi0", "spi1", "spi_negative", "spi_invalid")
    cases, mismatches, differences = 0, 0, []
    for case in product((0, 1), (0, 1), (0, 1), (0, 1), (0, 1), (1, 4),
                        ("", "gpiod_direction_output", "irq_set_irq_type",
                         "devm_request_threaded_irq"), (0, 1)):
        for operation in operations:
            left, right = stock.scenario(case, operation), candidate.scenario(case, operation)
            cases += 1
            if left != right:
                mismatches += 1
                if len(differences) < 8:
                    differences.append({"case": case, "operation": operation,
                                        "stock": left, "candidate": right})
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "mismatch_count": mismatches, "differences": differences,
                      "limitations": ["IRQ, GPIO, callbacks and delays are mocked",
                                      "No real hardware, probe, I2C or user memory tested"]}, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
