#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare LLCC descriptor access and early error paths in ARM64 emulation."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, arm


class LLCC(Module):
    def service(self, uc, pc, size, ctx):
        raise AssertionError("Unexpected kernel service " + self.names[pc])

    def setup(self, state, slice_id, slice_size):
        desc, data = MEM + 0x1000, MEM + 0x2000
        self.put(desc, bytes(32))
        self.u32(desc, slice_id)
        self.u64(desc + 8, slice_size)
        self.u32(desc + 16, 0)
        self.u64(self.symbols["drv_data"], data if state == "ready" else -517)
        return desc

    def scenario(self, state, slice_id, slice_size, arg):
        desc = self.setup(state, slice_id, slice_size)
        pointer = {"null": 0, "error": MASK - 21, "valid": desc}[arg]
        result = []
        for name in ("llcc_get_slice_id", "llcc_get_slice_size", "llcc_slice_putd"):
            result.append(self.invoke(name, pointer) & (0xffffffff if name == "llcc_get_slice_id" else MASK))
        if state == "deferred":
            result.append(self.invoke("llcc_slice_getd", slice_id) & MASK)
        if state == "deferred" or arg != "valid":
            for name in ("llcc_slice_activate", "llcc_slice_deactivate"):
                result.append(self.invoke(name, pointer) & 0xffffffff)
        return result, bytes(self.uc.mem_read(desc, 32))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (LLCC(path, large_sections=True) for path in (a.stock, a.candidate))
    cases = 0
    for case in itertools.product(("deferred", "ready"), (0, 1, 31, 0xffffffff),
                                  (0, 4096, 0x100000000, MASK), ("null", "error", "valid")):
        left, right = stock.scenario(*case), candidate.scenario(*case)
        if left != right:
            raise AssertionError((case, left, right))
        cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "differences": 0,
                      "scope": ["descriptor getters and put with zero refcount",
                                "deferred get and activation/deactivation invalid arguments"],
                      "limits": ["No MMIO, locking, probe, suspend or physical cache behavior tested."]},
                     indent=2))


if __name__ == "__main__":
    main()
