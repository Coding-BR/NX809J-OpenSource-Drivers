#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ST21NFC probe decisions with mocked kernel services and ping results."""
import argparse
import hashlib
import json
import struct
from itertools import product
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, STUB, MASK, arm
from unicorn import UC_HOOK_CODE


class ProbeModule(Module):
    def __init__(self, path):
        super().__init__(path)
        ping = self.symbols["st21nfc_ping"]
        self.uc.hook_add(UC_HOOK_CODE, self.ping_hook, begin=ping, end=ping)

    def ping_hook(self, uc, pc, size, ctx):
        result = self.pings[min(self.ping_index, len(self.pings) - 1)]
        self.ping_index += 1
        self.events.append(("ping", result))
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("_printk", "__mutex_init", "__init_waitqueue_head",
                    "mutex_lock", "mutex_unlock", "devm_gpiod_put", "desc_to_gpio"):
            pass
        elif name == "test_functionality":
            result = int(self.supports_i2c)
        elif name == "devm_kmalloc":
            result = 0 if self.failure == "allocation" else MEM + 0x2000
            self.put(MEM + 0x2000, bytes(0x3d8))
        elif name == "devm_gpiod_get":
            gpio = self.string(b).decode()
            self.events.append((name, gpio, c & 0xffffffff))
            if gpio in self.missing:
                result = -2
            else:
                result = {"irq": MEM + 0x5000, "reset": MEM + 0x5100,
                          "pidle": MEM + 0x5200, "clkreq": MEM + 0x5300}[gpio]
        elif name == "device_property_present":
            prop = self.string(b).decode()
            self.events.append((name, prop))
            result = int(self.property_enabled)
        elif name == "alloc_workqueue":
            self.events.append((name, b & 0xffffffff, c & 0xffffffff))
            result = 0 if self.failure == "workqueue" else MEM + 0x6000
        elif name == "gpiod_to_irq":
            result = 43 if a == MEM + 0x5200 else 42
        elif name == "irq_set_irq_type":
            self.events.append((name, a & 0xffffffff, b & 0xffffffff))
            result = -5 if self.failure == "irq_type" else 0
        elif name == "devm_request_threaded_irq":
            handler = next((key for key, value in self.symbols.items() if value == c), hex(c))
            self.events.append((name, b & 0xffffffff, handler, self.x(4)))
            result = -5 if self.failure == "irq_request" else 0
        elif name == "of_property_read_u32_index":
            self.events.append((name, self.string(b).decode(), c & 0xffffffff))
            self.u32(d, 0)
            result = -22 if self.failure == "clock_property" else 0
        elif name == "of_property_read_variable_u32_array":
            self.events.append((name, self.string(b).decode()))
            self.u32(c, 3)
            result = 0
        elif name in ("gpiod_set_value", "gpiod_direction_output", "gpiod_direction_input"):
            self.events.append((name, a - MEM, b & 0xffffffff if name != "gpiod_direction_input" else None))
        elif name in ("msleep", "usleep_range_state"):
            self.events.append((name, a, b if name == "usleep_range_state" else 0))
        elif name in ("misc_register", "sysfs_create_group"):
            self.events.append((name,))
            result = -5 if self.failure == name else 0
        elif name == "zlog_register_client":
            self.events.append((name,))
            result = MEM + 0x6100
        elif name == "wakeup_source_register":
            self.events.append((name,))
            result = MEM + 0x6200
        elif name in ("misc_deregister", "destroy_workqueue", "devm_free_irq", "sysfs_remove_file_ns"):
            pass  # Device-managed cleanup and explicit cleanup can differ.
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, case):
        (self.supports_i2c, has_pidle, has_clkreq, self.property_enabled,
         self.failure, self.pings) = case
        self.missing = set()
        if not has_pidle:
            self.missing.add("pidle")
        if not has_clkreq:
            self.missing.add("clkreq")
        if self.failure in ("irq", "reset"):
            self.missing.add(self.failure)
        self.events, self.ping_index = [], 0
        client, adapter, algo = MEM + 0x3000, MEM + 0x4000, MEM + 0x4800
        self.put(client, bytes(0x400))
        self.put(adapter, bytes(0x400))
        self.put(algo, bytes(0x100))
        self.u64(client + 0x18, adapter)
        self.u64(client + 0x308, MEM + 0x7000)
        self.u64(adapter + 0x10, algo)
        self.u64(algo + 0x20, STUB + 0x7f00)
        self.names[STUB + 0x7f00] = "test_functionality"
        self.put(STUB + 0x7f00, struct.pack("<I", 0xd65f03c0))
        self.put(STUB + 0x7efc, struct.pack("<I", 0x7cc2eb16))
        ret = self.invoke("st21nfc_probe", client) & 0xffffffff
        return (ret, self.events, self.read(adapter + 0x6c, 4),
                self.read(client + 0x3b4, 4))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = ProbeModule(args.stock), ProbeModule(args.candidate)
    cases, mismatches, differences = 0, 0, []
    for case in product((False, True), (False, True), (False, True), (False, True),
                        ("", "allocation", "irq", "reset", "workqueue", "irq_type",
                         "irq_request", "clock_property", "misc_register", "sysfs_create_group"),
                        ((0,), (-19, 0), (-19,))):
        left, right = stock.scenario(case), candidate.scenario(case)
        cases += 1
        if left != right:
            mismatches += 1
            if len(differences) < 5:
                differences.append({"case": case, "stock": left, "candidate": right})
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "mismatch_count": mismatches, "differences": differences,
                      "limitations": ["Ping, allocation, GPIO and kernel services are mocked",
                                      "Resource cleanup, real probe and hardware are not tested"]}, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
