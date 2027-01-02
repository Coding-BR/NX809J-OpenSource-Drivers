#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare PMU library lookups using simulated CPU masks and event tables."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM


class PMULibrary(Module):
    external_data = {"__cpu_possible_mask": MEM + 0x1000, "__per_cpu_offset": MEM + 0x2000}

    def setup(self, initialized, events):
        self.byte(self.symbols["qcom_pmu_inited"], int(initialized))
        self.put(MEM + 0x1000, bytes(0x2000))
        self.u32(MEM + 0x1000, 0b101)
        self.put(MEM + 0x3000, bytes(0x200))
        self.u64(self.symbols["cpu_ev_data"], MEM + 0x3000)
        self.u32(MEM + 0x3000 + 0x148, len(events))
        for i, (event, cid) in enumerate(events):
            self.u32(MEM + 0x3000 + 8 + i * 0x28, event)
            self.u32(MEM + 0x3000 + 8 + i * 0x28 + 0x24, cid)

    def call(self, name, *args):
        value = self.invoke(name, *args) & 0xffffffff
        return value if value < 0x80000000 else value - 0x100000000


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (PMULibrary(path, large_sections=True) for path in (a.stock, a.candidate))
    cases = 0
    tables = ((), ((0x11, 0),), ((0x11, 0), (0x08, 2), (0x17, 3)))
    for initialized, events, cpu, event in itertools.product((False, True), tables, (0, 1, 2, 31), (0, 8, 0x11, 0x17, 0xffff)):
        if not initialized:
            supported = cid = -517
        elif event == 0 or cpu not in (0, 2):
            supported = cid = -22
        else:
            mapping = dict(events)
            supported = 0 if event in mapping else -2
            cid = mapping.get(event, -2)
        for mod in (stock, candidate):
            mod.setup(initialized, events)
        for name, expected in (("qcom_pmu_event_supported", supported), ("qcom_get_cpucp_id", cid)):
            left, right = stock.call(name, event, cpu), candidate.call(name, event, cpu)
            if (left, right) != (expected, expected):
                raise AssertionError((name, initialized, events, cpu, event, expected, left, right))
            cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "differences": 0,
                      "limits": ["CPU masks and event tables are synthetic.",
                                 "No hardware counters, probe or suspend tested."]}, indent=2))


if __name__ == "__main__":
    main()
