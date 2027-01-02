#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected Goodix probe and cleanup paths with mocked kernel services."""
import argparse
from itertools import product
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK
from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm


class Probe(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        for name in ("gf_cleanup", "list_del"):
            addr = self.symbols[name]
            self.uc.hook_add(UC_HOOK_CODE, self.internal, begin=addr, end=addr)

    def internal(self, uc, pc, size, ctx):
        name = next(n for n in ("gf_cleanup", "list_del") if self.symbols[n] == pc)
        self.events.append((name, self.x(0) == self.symbols["gf"] + (8 if name == "list_del" else 0)))
        if name == "list_del":
            head = self.symbols["device_list"]
            self.u64(head, head)
            self.u64(head + 8, head)
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "_printk":
            pass
        elif name in ("mutex_lock", "mutex_unlock"):
            self.events.append((name,))
        elif name == "alloc_workqueue":
            self.events.append((name, self.string(a).decode(), b, c, self.string(d).decode()))
            result = 0 if self.failure == "workqueue" else MEM + 0x5000
        elif name == "init_timer_key":
            self.events.append((name, c, d, self.x(4)))
        elif name == "queue_delayed_work_on":
            self.events.append((name, a, b == MEM + 0x5000, self.x(3)))
        elif name == "device_create":
            self.events.append((name, b == MEM + 0x2000, c & 0xffffffff, self.string(self.x(4)).decode()))
            result = MASK - 4 if self.failure == "device" else MEM + 0x6000
        elif name == "input_allocate_device":
            self.events.append((name,))
            result = 0 if self.failure == "input_alloc" else MEM + 0x3000
        elif name == "input_set_capability":
            self.events.append((name, a == MEM + 0x3000, b & 0xffffffff, c & 0xffffffff))
        elif name == "input_register_device":
            self.events.append((name, a == MEM + 0x3000))
            result = -5 if self.failure == "input_register" else 0
        elif name == "input_free_device":
            self.events.append((name, a == MEM + 0x3000))
        elif name == "wakeup_source_add":
            self.events.append((name, a == self.symbols["fp_wakelock"]))
        elif name == "device_destroy":
            self.events.append((name, b & 0xffffffff))
        elif name == "__list_add_valid_or_report":
            self.events.append((name,))
        else:
            raise AssertionError("Unexpected service: " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, failure, minors):
        gf, head = self.symbols["gf"], self.symbols["device_list"]
        self.put(gf, bytes(272))
        self.u64(head, head)
        self.u64(head + 8, head)
        self.u64(self.symbols["minors"], minors)
        self.put(MEM + 0x3000, bytes(0x100))
        self.failure, self.events = failure, []
        result = self.invoke("gf_probe", MEM + 0x2000) & 0xffffffff
        name = self.read(MEM + 0x3000, 8)
        return (result, self.read(gf, 4), self.read(gf + 0x70, 1),
                self.read(self.symbols["minors"], 8),
                self.read(head, 8) == gf + 8, self.read(gf + 0x18, 8) == MEM + 0x2000,
                self.string(name).decode() if name else "", self.events[:])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = Probe(a.stock), Probe(a.candidate)
    differences, count = [], 0
    for case in product(("none", "workqueue", "device", "input_alloc", "input_register"),
                        (0, 1, 0x7fffffff, 0xffffffff)):
        left, right = stock.scenario(*case), candidate.scenario(*case)
        count += 1
        if left != right:
            differences.append({"case": case, "stock": left, "candidate": right})
    print(json.dumps({"status": "SELECTED_SIMULATION_MATCH" if not differences else "DIFFERENCES",
                      "cases": count, "difference_count": len(differences),
                      "first_differences": differences[:8], "hardware_tested": False}, indent=2))


if __name__ == "__main__":
    main()
