#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare WALT giant-task classification with distinct capacity sources."""
import argparse
import itertools
import json
import struct
from pathlib import Path

from test_sched_walt_nbia_emulation import Image, ARGS, RING, arm, UC_HOOK_CODE, digest


class GiantImage(Image):
    def __init__(self, path):
        super().__init__(path)
        self.calls = []
        address = self.symbols["fixup_cumulative_runnable_avg"]

        def cumulative(uc, pc, size, _):
            self.calls.append(tuple(uc.reg_read(ARGS[i]) for i in range(5)))
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))

        self.uc.hook_add(UC_HOOK_CODE, cumulative, begin=address, end=address)
        self.task, self.rq = RING + 0xb000, RING + 0x10000
        self.array = RING + 0x1000
        self.wrqs = [RING + 0x40000 + cpu * 0x3000 for cpu in range(4)]
        self.put(self.symbols["cpu_array"], "<Q", RING + 0x1100)
        self.put(RING + 0x1100, "<Q", self.array)
        self.put(self.array, "<4Q", 1, 2, 4, 8)
        for cpu, address in enumerate(self.wrqs):
            offset = (address - self.symbols["walt_rq"]) & ((1 << 64) - 1)
            self.put(RING + 0xf0000 + cpu * 8, "<Q", offset)

    def put(self, address, fmt, *values):
        self.uc.mem_write(address, struct.pack(fmt, *values))

    def step(self, clusters, cpu, capacity, arch_capacity, prio, flags, count, demand):
        self.put(self.symbols["num_sched_clusters"], "<I", clusters)
        self.put(self.rq + 0xe30, "<I", cpu)
        wts = self.task + 0x1440
        self.put(wts, "<I", flags)
        self.put(wts + 0x9e, "<HH", 300, 400)
        self.put(self.task + 0x94, "<I", prio)
        selected = clusters - 2 if clusters >= 2 else 0
        for index, address in enumerate(self.wrqs):
            self.put(address + 0x278, "<Q", capacity if index == selected else (capacity + 257) % 1025)
            # Image resolves the external cpu_scale to sau_normal_util + 0x1000.
            scale_offset = self.symbols["sau_normal_util"] + 0x1000 - self.symbols["walt_rq"]
            self.put(address + scale_offset, "<Q",
                     arch_capacity if index == selected else (arch_capacity + 257) % 1025)
            self.put(address + 0x20, "<i", count)
        self.calls = []
        self.call("fixup_walt_sched_stats_common", self.rq, self.task, demand, 500)
        calls = [tuple((a - self.wrqs[cpu] if i == 2 else a) for i, a in enumerate(call))
                 for call in self.calls]
        flags = bytes(self.uc.mem_read(wts, 4))
        count = bytes(self.uc.mem_read(self.wrqs[cpu] + 0x20, 4))
        return flags, count, calls


def compare(stock, candidate):
    images = [GiantImage(stock), GiantImage(candidate)]
    cases, failures, examples = 0, 0, []
    for args in itertools.product((1, 2, 3, 4), range(4), (256, 512, 768, 1024),
                                  (256, 1024), (99, 100, 120), (0, 4, 16, 20),
                                  (0, 1, 5), (0, 175, 350, 525, 700, 1024)):
        states = [image.step(*args) for image in images]
        cases += 1
        if states[0] != states[1]:
            failures += 1
            if len(examples) < 5:
                examples.append(list(args))
    return {"cases": cases, "failures": failures, "first_failures": examples}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--previous", type=Path)
    p.add_argument("--report", type=Path)
    a = p.parse_args()
    result = compare(a.stock, a.candidate)
    report = {"scope": "ARM64 giant classification; cumulative accounting stubbed, no device test",
              "stock_sha256": digest(a.stock), "candidate_sha256": digest(a.candidate),
              "candidate": result, "passed": result["failures"] == 0}
    if a.previous:
        previous = compare(a.stock, a.previous)
        report["previous"] = {"sha256": digest(a.previous), **previous}
        report["passed"] = report["passed"] and previous["failures"] > 0
    output = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if a.report:
        a.report.write_text(output)
    print(output, end="")
    raise SystemExit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
