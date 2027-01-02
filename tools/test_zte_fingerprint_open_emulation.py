#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare gf_open paths with simulated kernel services in ARM64 emulation."""
import argparse
from itertools import product
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import arm64_const as arm


class OpenProbe(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        for name in ("gf_parse_dts", "gf_irq_num", "gf_hw_reset", "gf_cleanup"):
            addr = self.symbols[name]
            self.uc.hook_add(UC_HOOK_CODE, self.internal, begin=addr, end=addr)
        sentinel_field = self.symbols["device_list"] + 0x70
        self.uc.hook_add(UC_HOOK_MEM_WRITE, self.sentinel_write,
                         begin=sentinel_field, end=sentinel_field + 7)

    def sentinel_write(self, uc, access, address, size, value, ctx):
        self.events.append(("list_sentinel_write", size, value))

    def internal(self, uc, pc, size, ctx):
        name = next(n for n in ("gf_parse_dts", "gf_irq_num", "gf_hw_reset", "gf_cleanup")
                    if self.symbols[n] == pc)
        self.events.append(name)
        value = {"gf_parse_dts": self.parse_result, "gf_irq_num": 42,
                 "gf_hw_reset": 0, "gf_cleanup": 0}[name]
        uc.reg_write(arm.UC_ARM64_REG_X0, value & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("_printk", "mutex_lock", "mutex_unlock"):
            pass
        elif name == "zlog_register_client":
            self.events.append(name)
            result = MEM + 0x5000 if self.zlog else 0
        elif name == "nonseekable_open":
            self.events.append(name)
        elif name == "request_threaded_irq":
            self.events.append((name, a & 0xffffffff, b == 0, c == self.symbols["gf_irq"],
                                d & 0xffffffff))
            result = self.irq_result
        elif name == "irq_set_irq_wake":
            self.events.append((name, a & 0xffffffff, b & 0xffffffff))
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        else:
            raise AssertionError("Unexpected service: " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, match, refcount, parse_result, irq_result, zlog):
        head = self.symbols["device_list"]
        dev, inode, file = MEM + 0x1000, MEM + 0x2000, MEM + 0x3000
        self.put(dev, bytes(0x200))
        self.put(inode, bytes(0x100))
        self.put(file, bytes(0x100))
        self.u32(dev, 0x1234)
        self.u32(dev + 0x38, refcount)
        self.u32(inode + 0x4c, 0x1234 if match else 0x5678)
        self.u64(head, dev + 8)
        self.u64(head + 8, dev + 8)
        self.u64(dev + 8, head)
        self.u64(dev + 16, head)
        self.events = []
        self.parse_result, self.irq_result, self.zlog = parse_result, irq_result, zlog
        result = self.invoke("gf_open", inode, file) & 0xffffffff
        return (result, self.events[:], self.read(dev + 0x38, 4),
                self.read(dev + 0x44, 4), self.read(dev + 0x48, 4),
                self.read(dev + 0x70, 1), self.read(file + 0x20, 8) == dev)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = OpenProbe(a.stock), OpenProbe(a.candidate)
    count = sentinel_cases = 0
    for case in product((False, True), (0, 1), (0, -5), (0, -5), (False, True)):
        left, right = stock.scenario(*case), candidate.scenario(*case)
        if left != right:
            raise AssertionError((case, left, right))
        if any(isinstance(event, tuple) and event[0] == "list_sentinel_write" for event in left[1]):
            sentinel_cases += 1
        count += 1
    print(json.dumps({"status": "SELECTED_SIMULATION_MATCH", "cases": count,
                      "list_sentinel_write_cases": sentinel_cases,
                      "hardware_tested": False}, indent=2))


if __name__ == "__main__":
    main()
