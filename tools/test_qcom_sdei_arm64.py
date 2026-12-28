#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare SDEI lifecycle and callbacks with simulated ARM64 firmware."""
import argparse
from itertools import product
import json
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, MASK

WDG = 0x40000000
REG_SIZE = 0x150


class Sdei(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        entry = self.symbols["sdei_wdg_bite_cb"]
        self.uc.hook_add(UC_HOOK_CODE, self.hypervisor, begin=entry, end=entry + 0x200)
        base = self.symbols["regs_before_sdei"] & ~4095
        self.uc.mem_map(base + 4096, 4096)
        self.u64(self.externals["__per_cpu_offset"], 0)
        self.u64(self.externals["__per_cpu_offset"] + 8, 4096)
        self.u32(self.externals["__cpu_possible_mask"], 3)

    def hypervisor(self, uc, pc, size, ctx):
        if bytes(uc.mem_read(pc, 4)) == bytes.fromhex("020000d4"):
            self.events.append(("hvc", self.x(0), self.x(1), self.x(2)))
            uc.reg_write(arm.UC_ARM64_REG_PC, pc + 4)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name == "on_each_cpu_cond_mask":
            self.events.append((name, b == self.symbols["register_cpu_mpidr"], self.x(3)))
        elif name in ("sdei_event_register", "sdei_event_enable",
                      "sdei_event_disable", "sdei_event_unregister"):
            event = a & 0xffffffff
            if name == "sdei_event_register":
                callback = next((n for n in ("sdei_standard_cb", "sdei_wdg_bite_cb")
                                 if self.symbols[n] == b), None)
                self.events.append((name, event, callback, c))
            else:
                self.events.append((name, event))
            if self.fail == (name, event):
                result = -5
        elif name == "memcpy":
            data = bytes(uc.mem_read(b, c))
            self.put(a, data)
            result = a
        elif name == "show_regs":
            self.events.append((name, bytes(uc.mem_read(a, REG_SIZE)).hex()))
        elif name == "_printk":
            pass
        elif name == "__platform_driver_register":
            result = self.fail[1] if self.fail and self.fail[0] == name else 0
            self.events.append((name,))
        elif name == "platform_driver_unregister":
            self.events.append((name,))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def lifecycle(self, fail):
        self.events, self.fail = [], fail
        a = self.invoke("init_module") & 0xffffffff
        b = self.invoke("qcom_sdei_driver_probe", 0) & 0xffffffff
        self.invoke("qcom_sdei_driver_remove", 0)
        self.invoke("cleanup_module")
        return a, b, list(self.events)

    def callbacks(self, cpu):
        self.events, self.fail = [], None
        self.u32(MEM + 0x8000 + 0x28, cpu)
        self.put(MEM + 0x4000, bytes([0x11]) * REG_SIZE)
        self.put(MEM + 0x5000, bytes([0x22]) * REG_SIZE)
        base = self.symbols["regs_before_sdei"]
        self.put(base, bytes(REG_SIZE))
        self.put(base + 4096, bytes(REG_SIZE))
        self.u64(self.symbols["cpu_mpidr"], 0x100)
        self.u64(self.symbols["cpu_mpidr"] + 4096, 0x200)
        a = self.invoke("sdei_standard_cb", 0, MEM + 0x4000, 0) & 0xffffffff
        b = self.invoke("sdei_wdg_bite_cb", WDG, MEM + 0x5000, 0) & 0xffffffff
        return a, b, list(self.events), bytes(self.uc.mem_read(base + cpu * 4096, REG_SIZE)).hex()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = Sdei(args.stock), Sdei(args.candidate)
    failures = [None, ("__platform_driver_register", -5)]
    failures += list(product(("sdei_event_register", "sdei_event_enable",
                              "sdei_event_disable", "sdei_event_unregister"), (0, WDG)))
    for fail in failures:
        a, b = stock.lifecycle(fail), candidate.lifecycle(fail)
        if a != b:
            raise AssertionError(f"lifecycle {fail}: {a} != {b}")
    for cpu in range(2):
        a, b = stock.callbacks(cpu), candidate.callbacks(cpu)
        if a != b:
            raise AssertionError(f"callbacks {cpu}: {a} != {b}")
    print(json.dumps({"lifecycle_cases": len(failures), "callback_cases": 2,
                      "match": True, "scope": "ARM64 with mocked SDEI and HVC"}, indent=2))


if __name__ == "__main__":
    main()
