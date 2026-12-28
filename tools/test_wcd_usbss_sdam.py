#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the SDAM interrupt handler with mocked NVMEM and power services."""
import argparse
from itertools import product
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_soc_fan_emulation import MEM, MASK
from test_wcd_usbss_switch import Switch


class Sdam(Switch):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name == "nvmem_cell_read":
            self.events.append((name,))
            self.u64(self.x(1), 1)
            result = MASK - 4 if self.read_error else MEM + 0x4000
            uc.reg_write(arm.UC_ARM64_REG_X0, result)
        elif name == "kfree":
            self.events.append((name, self.x(0) == MEM + 0x4000))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        else:
            super().service(uc, pc, size, ctx)

    def run(self, requested, current, suspended, compliance, read_error, pm_result):
        self.events, self.regs = [], {}
        self.read_error, self.pm_result = read_error, pm_result
        p = MEM + 0x1000
        self.put(p, bytes(0x400))
        self.put(MEM + 0x6000, bytes(0x300))
        self.u64(self.symbols["wcd_usbss_ctxt_"], p)
        self.u64(p, MEM + 0x7000)
        self.u64(p + 8, MEM + 0x6000)
        self.u64(p + 0x208, MEM + 0x5000)
        self.u32(p + 0x1fc, current)
        self.byte(p + 0x210, suspended)
        self.byte(p + 0x218, compliance)
        self.byte(MEM + 0x4000, requested)
        rc = self.invoke("wcd_usbss_sdam_notifier_handler", 0, p) & 0xffffffff
        return (rc, bytes(self.uc.mem_read(p + 0x1fc, 0x1c)).hex(),
                self.read(MEM + 0x4000, 1), list(self.events), dict(self.regs))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = Sdam(args.stock, True), Sdam(args.candidate, True)
    count = 0
    for case in product(range(10), (0, 2, 7), range(2), range(2), range(2), (0, -5, -13)):
        a, b = stock.run(*case), candidate.run(*case)
        if a != b:
            raise AssertionError(f"{case}: {a} != {b}")
        count += 1
    print(json.dumps({"cases": count, "match": True,
                      "scope": "SDAM IRQ with mocked NVMEM, regmap and runtime PM"}, indent=2))


if __name__ == "__main__":
    main()
