#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare PCIe register mask writes in ARM64 emulation with synthetic MMIO."""
import argparse
from itertools import product
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM
from unicorn import arm64_const as arm


class Pci(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name not in ("log_read_mmio", "log_post_read_mmio",
                        "log_write_mmio", "log_post_write_mmio"):
            raise AssertionError("Unexpected service: " + name)
        # Logging is suppressed. Record the operation and register address.
        address = self.x(1 if "read" in name and "post" not in name else 2)
        assert address == MEM + 0x1000, (name, hex(address))
        self.events.append(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def mask(self, initial, clear, set_bits):
        address = MEM + 0x1000
        self.u32(address, initial)
        self.events = []
        self.invoke("msm_pcie_write_mask", address, clear, set_bits)
        result = self.read(address, 4)
        assert result == ((initial & ~clear) | set_bits) & 0xffffffff
        assert self.events == ["log_read_mmio", "log_post_read_mmio",
                               "log_write_mmio", "log_post_write_mmio",
                               "log_read_mmio", "log_post_read_mmio"], self.events
        return result, self.events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = Pci(args.stock), Pci(args.candidate)
    values = (0, 1, 0xff, 0xff00, 0xff0000, 0x80000000, 0x55555555, 0xffffffff)
    count = 0
    for case in product(values, repeat=3):
        assert stock.mask(*case) == candidate.mask(*case), case
        count += 1
    print(json.dumps({"status": "SELECTED_SIMULATION_MATCH", "mask_cases": count,
                      "hardware_tested": False}, indent=2))


if __name__ == "__main__":
    main()
