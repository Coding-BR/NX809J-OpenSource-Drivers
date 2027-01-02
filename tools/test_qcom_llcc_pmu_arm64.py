#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare PMU type lookup and event acceptance without touching hardware."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK


class PMU(Module):
    def service(self, uc, pc, size, ctx):
        raise AssertionError("Unexpected kernel service " + self.names[pc])

    def lookup(self, present, pmu_type):
        ptr, out = MEM + 0x1000, MEM + 0x2000
        self.put(ptr, bytes(128))
        self.u32(ptr + 0x40, pmu_type)
        self.u32(out, 0xdeadbeef)
        self.u64(self.symbols["llccpmu"], ptr if present else 0)
        ret = self.invoke("qcom_llcc_pmu_hw_type", out) & 0xffffffff
        return ret, self.read(out, 4)

    def event(self, config):
        event = MEM + 0x3000
        self.put(event, bytes(0x300))
        self.u64(event + 0xe0, config)
        self.u64(event + 0x178, 0xdeadbeef)
        ret = self.invoke("qcom_llcc_event_init", event) & 0xffffffff
        return ret, self.read(event + 0x178, 8)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (PMU(path, large_sections=True) for path in (a.stock, a.candidate))
    cases = 0
    for present, kind in itertools.product((False, True), (0, 1, 11, 0xffffffff)):
        left, right = stock.lookup(present, kind), candidate.lookup(present, kind)
        if left != right:
            raise AssertionError(("lookup", present, kind, left, right))
        cases += 1
    for config in (0, 1, 0xfff, 0x1000, 0x1001, 0xffffffff, MASK):
        left, right = stock.event(config), candidate.event(config)
        if left != right:
            raise AssertionError(("event", config, left, right))
        cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "differences": 0,
                      "scope": ["PMU type lookup", "event configuration acceptance"],
                      "limits": ["Offsets follow the stock ARM64 disassembly.",
                                 "No MMIO, counters, probe or suspend tested."]}, indent=2))


if __name__ == "__main__":
    main()
