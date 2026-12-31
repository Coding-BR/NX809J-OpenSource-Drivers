#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the WALT rotation checkpoint against the stock ARM64 routine."""
import argparse
import itertools
import json
import struct
from pathlib import Path

from test_sched_walt_nbia_emulation import Image, ARGS, RING, arm, UC_HOOK_CODE, digest


class RotationImage(Image):
    def __init__(self, path):
        super().__init__(path)
        self.updates = 0
        address = self.symbols["update_smart_freq_capacities"]

        def update(uc, pc, size, _):
            self.updates += 1
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))

        self.uc.hook_add(UC_HOOK_CODE, update, begin=address, end=address)

    def stub(self, uc, pc, external):
        if external.get(pc) == "__sw_hweight64":
            uc.reg_write(ARGS[0], uc.reg_read(ARGS[0]).bit_count())
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
        else:
            super().stub(uc, pc, external)

    def address(self, name):
        # The old candidate optimized away this state because it never changed
        # plenty_giant_tasks. Keep an inert slot to expose the missing state.
        if name == "walt_rotation_checkpoint.high_perf_state_hyst_start_ts":
            return self.symbols.get(name, RING + 0xc000)
        return self.symbols[name]

    def write(self, name, fmt, *values):
        self.uc.mem_write(self.address(name), struct.pack(fmt, *values))

    def reset(self, clusters, prev, enabled, stop, high):
        for name, value in (("max_possible_cluster_id", int(clusters > 1)),
                            ("min_possible_cluster_id", 0),
                            ("num_sched_clusters", clusters),
                            ("sched_boost_type", 0),
                            ("sysctl_sched_walt_rotate_big_tasks", 1)):
            self.write(name, "<I", value)
        self.write("plenty_giant_tasks", "<B", prev)
        self.write("walt_rotation_enabled", "<B", enabled)
        self.write("walt_rotation_stop_hyst_start_ts", "<Q", stop)
        self.write("walt_rotation_checkpoint.high_perf_state_hyst_start_ts", "<Q", high)
        self.write("high_perf_cluster_freq_cap", "<4I", 111, 222, 333, 444)
        self.write("freq_cap", "<12I", *range(1000, 1012))
        self.updates = 0

    def step(self, mask, nr, boost, rotate, now):
        self.uc.mem_write(self.stubs["__cpu_possible_mask"], struct.pack("<I", mask))
        self.write("sched_boost_type", "<I", boost)
        self.write("sysctl_sched_walt_rotate_big_tasks", "<I", rotate)
        self.call("walt_rotation_checkpoint", now, nr & 0xffffffff)
        names = (("plenty_giant_tasks", 1), ("walt_rotation_enabled", 1),
                 ("walt_rotation_stop_hyst_start_ts", 8),
                 ("walt_rotation_checkpoint.high_perf_state_hyst_start_ts", 8),
                 ("freq_cap", 48))
        return tuple(bytes(self.uc.mem_read(self.address(name), size)) for name, size in names), self.updates


def compare(stock, candidate):
    images = [RotationImage(stock), RotationImage(candidate)]
    cases, failures, examples = 0, 0, []
    # Include unsigned comparisons, threshold boundaries, topology and state transitions.
    for clusters, prev, enabled, mask, nr, boost, rotate, age in itertools.product(
            (1, 2, 4), (0, 1), (0, 1), (0, 1, 0x55, 0xff, 0xffffffff),
            (-1, 0, 1, 4, 8, 32), (0, 1), (0, 1), (0, 9999999999, 10000000000, 10000000001)):
        for image in images:
            image.reset(clusters, prev, enabled, 100, 100)
        for now, count in ((100 + age, nr), (101 + age, 0), (102 + age, 8)):
            states = [image.step(mask, count, boost, rotate, now) for image in images]
            cases += 1
            if states[0] != states[1]:
                failures += 1
                if len(examples) < 5:
                    examples.append([clusters, prev, enabled, mask, count, boost, rotate, now])
    return {"scope": "ARM64 checkpoint emulation; frequency update stubbed, no device test",
            "stock_sha256": digest(stock), "candidate_sha256": digest(candidate),
            "cases": cases, "failures": failures, "first_failures": examples, "passed": failures == 0}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--candidate", required=True, type=Path)
    p.add_argument("--previous", type=Path, help="Previous candidate for regression comparison")
    p.add_argument("--report", type=Path)
    a = p.parse_args()
    report = compare(a.stock, a.candidate)
    if a.previous:
        previous = compare(a.stock, a.previous)
        report["previous"] = {"sha256": previous["candidate_sha256"],
                              "cases": previous["cases"], "failures": previous["failures"]}
        report["passed"] = report["passed"] and previous["failures"] > 0
    output = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if a.report:
        a.report.write_text(output)
    print(output, end="")
    raise SystemExit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
