#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected Goodix ioctl paths with mocked kernel services on ARM64."""
import argparse
from itertools import product
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK
from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm


class IoctlProbe(Module):
    helpers = ("_inline_copy_from_user", "_inline_copy_to_user", "gf_hw_reset",
               "gf_power_on", "gf_power_off", "gf_enable_irq", "gf_disable_irq",
               "gf_cleanup", "nav_event_input")

    def __init__(self, path):
        super().__init__(path, large_sections=True)
        for name in self.helpers:
            addr = self.symbols[name]
            self.uc.hook_add(UC_HOOK_CODE, self.helper, begin=addr, end=addr)

    def helper(self, uc, pc, size, ctx):
        name = next(n for n in self.helpers if self.symbols[n] == pc)
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name in ("_inline_copy_from_user", "_inline_copy_to_user"):
            if name == "_inline_copy_to_user":
                c = 1  # This helper is specialized for the one-byte netlink ID.
            self.events.append((name, c, self.fault))
            if self.fault:
                result = c
            else:
                try:
                    self.put(a, bytes(uc.mem_read(b, c)))
                except Exception as exc:
                    raise AssertionError((name, hex(a), hex(b), hex(c), hex(self.x(3)))) from exc
        elif name == "gf_hw_reset":
            self.events.append((name, a == self.symbols["gf"], b & 0xffffffff))
        elif name in ("gf_power_on", "gf_power_off", "gf_disable_irq", "gf_cleanup"):
            self.events.append((name, a == self.symbols["gf"]))
        elif name == "nav_event_input":
            self.events.append((name, a & 0xffffffff))
        else:
            self.events.append((name,))
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        if name == "_printk":
            pass
        elif name == "input_event":
            self.events.append((name, a == MEM + 0x3000, b & 0xffffffff,
                                c & 0xffffffff, d & 0xffffffff))
        else:
            raise AssertionError("Unexpected service: " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def scenario(self, cmd, opened, fault, key, value):
        gf, user = self.symbols["gf"], MEM + 0x2000
        self.put(gf, bytes(272))
        self.byte(gf + 112, opened)
        self.u64(gf + 48, MEM + 0x3000)
        self.u32(user, key)
        self.u32(user + 4, value)
        self.events, self.fault = [], fault
        result = self.invoke("gf_ioctl", 0, cmd, user) & MASK
        return result, self.read(gf + 112, 1), bytes(self.uc.mem_read(user, 8)).hex(), self.events[:]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = IoctlProbe(args.stock), IoctlProbe(args.candidate)
    commands = (0, 0x6701, 0x6702, 0x6703, 0x6704, 0x40046705, 0x6706,
                0x6707, 0x6708, 0x40086709, 0x670a, 0x8001670b, 0x670c,
                0x4008670d, 0x4004670e, 0x80016700, 0x670f)
    count, differences = 0, []
    for case in product(commands, (0, 1), (False, True), (0, 1, 2, 5, 99), (0, 1, 2)):
        left, right = stock.scenario(*case), candidate.scenario(*case)
        count += 1
        if left != right:
            differences.append({"case": case, "stock": left, "candidate": right})
    print(json.dumps({"status": "SELECTED_SIMULATION_MATCH" if not differences else "DIFFERENCES",
                      "cases": count, "difference_count": len(differences),
                      "first_differences": differences[:12], "hardware_tested": False}, indent=2))


if __name__ == "__main__":
    main()
