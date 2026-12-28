#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare linked Alor debug clock probe with simulated clock providers."""
import argparse
from itertools import product
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, MASK


class DebugClock(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        self.muxes = {addr: name for name, addr in self.symbols.items()
                      if name.endswith("_debug_mux")}
        base = self.symbols["debugcc_alor_hws"]
        self.hws = {}
        for i in range(256):
            ptr = self.read(base + 8 * i, 8)
            if not ptr:
                break
            self.hws[ptr] = i
        assert len(self.muxes) == 10 and len(self.hws) > 50

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name == "__platform_driver_register":
            self.events.append((name,))
            result = self.init_rc
        elif name == "devm_clk_get":
            self.events.append((name, self.string(b)))
            result = MASK - 516 if self.stage == "xo" else MEM + 0x5000
        elif name == "map_debug_bases":
            label = self.muxes[c]
            self.events.append((name, self.string(b), label))
            result = self.failure if self.stage == "map" and label == self.target else 0
        elif name == "devm_clk_register":
            index = self.hws[b]
            self.events.append((name, index))
            result = MASK - 4 if self.stage == "hw" and index == self.target else MEM + 0x5000
        elif name == "devm_clk_register_debug_mux":
            label = self.muxes[b]
            self.events.append((name, label))
            result = -5 if self.stage == "mux" and label == self.target else 0
        elif name == "clk_debug_measure_register":
            self.events.append((name,))
            result = -5 if self.stage == "measure" else 0
        elif name == "clk_hw_get_name":
            self.put(MEM + 0x8000, b"clock\0")
            result = MEM + 0x8000
        elif name not in ("_dev_err", "_dev_info"):
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, stage, target, failure, init_rc):
        self.events = []
        self.stage, self.target, self.failure, self.init_rc = stage, target, failure, init_rc
        init = self.invoke("init_module") & 0xffffffff
        probe = self.invoke("clk_debug_alor_probe", MEM + 0x6000) & 0xffffffff
        return init, probe, list(self.events)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = DebugClock(args.stock), DebugClock(args.candidate)
    names = sorted(stock.muxes.values())
    cases = [("none", 0, 0, 0), ("xo", 0, 0, 0), ("measure", 0, 0, 0),
             ("none", 0, 0, -5)]
    cases += [(stage, name, err, 0) for stage, name, err in
              product(("map",), names, (-5, -53))]
    cases += [("mux", name, 0, 0) for name in names]
    cases += [("hw", index, 0, 0) for index in range(len(stock.hws))]
    for case in cases:
        a, b = stock.run(*case), candidate.run(*case)
        if a != b:
            raise AssertionError(f"{case}: {a} != {b}")
    print(json.dumps({"cases": len(cases), "match": True,
                      "scope": "linked ARM64 probe with mocked clock providers"}, indent=2))


if __name__ == "__main__":
    main()
