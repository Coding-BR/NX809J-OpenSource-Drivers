#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare core-control need decisions with the stock ARM64 routine."""
import argparse
import itertools
import json
import random
import struct
from pathlib import Path

from test_sched_walt_nbia_emulation import Image, ARGS, RING, arm, digest


class NeedImage(Image):
    def stub(self, uc, pc, external):
        name = external.get(pc)
        if name in ("_raw_spin_lock_irqsave", "_raw_spin_unlock_irqrestore",
                    "ktime_get", "__sw_hweight64"):
            a = uc.reg_read(ARGS[0])
            result = self.now if name == "ktime_get" else a.bit_count() if name == "__sw_hweight64" else 0
            uc.reg_write(ARGS[0], result)
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
        else:
            super().stub(uc, pc, external)

    def put(self, address, fmt, *values):
        self.uc.mem_write(address, struct.pack(fmt, *values))

    def step(self, case):
        (inited, enable, boost, active, minimum, maximum, nrrun, threshold,
         busy, assist, max_nr, strict, last, delay, now_ms, last_ms, stop, window,
         mask, paused, partial) = case
        cluster = RING + 0xb000
        self.uc.mem_write(cluster, bytes(0x130))
        for offset, value in ((0, inited), (0x88, enable)):
            self.put(cluster + offset, "<B", value)
        for offset, value in ((4, minimum), (0xc, maximum), (0x10, delay),
                              (0x44, active), (0x48, 8), (0x58, last),
                              (0x5c, threshold), (0x60, max_nr), (0x64, assist),
                              (0x68, busy), (0x8c, nrrun), (0x90, 0),
                              (0x94, boost), (0xf8, strict)):
            self.put(cluster + offset, "<I", value)
        self.put(cluster + 0x50, "<Q", mask)
        self.put(cluster + 0x70, "<q", last_ms)
        self.put(self.symbols["walt_rotation_stop_hyst_start_ts"], "<Q", stop)
        self.put(self.symbols["cpus_paused_by_us"], "<Q", paused)
        self.put(self.symbols["cpus_part_paused_by_us"], "<Q", partial)
        self.now = now_ms * 1000000 + 999999
        result = self.call("eval_need", cluster, window) & 0xffffffff
        return result, bytes(self.uc.mem_read(cluster + 0x58, 4)), bytes(self.uc.mem_read(cluster + 0x70, 8))


def vectors():
    rng = random.Random(809)
    for enable, boost, active, nrrun, stop_age in itertools.product(
            (0, 1), (0, 1), (0, 2, 4), (0, 1, 4), (0, 299999999, 300000000, 300000001)):
        yield (1, enable, boost, active, 1, 4, nrrun, 4, 0, 0, 0, 0,
               2, 10, 100, 90, 1000000000, 1000000000 + stop_age, 15, 3, 0)
    for _ in range(12000):
        active = rng.randrange(9)
        minimum = rng.randrange(4)
        maximum = rng.randrange(minimum, 9)
        now = rng.randrange(10, 1000)
        yield (rng.randrange(2), rng.randrange(2), rng.randrange(3), active,
               minimum, maximum, rng.randrange(10), rng.randrange(1, 10),
               rng.randrange(8), rng.randrange(4), rng.randrange(8), rng.randrange(8),
               rng.randrange(9), rng.randrange(100), now, rng.randrange(now + 2),
               rng.choice((0, 1000000000)), rng.choice((1000000000, 1299999999, 1300000000)),
               rng.randrange(256), rng.randrange(256), rng.randrange(256))


def compare(stock, candidate):
    images = NeedImage(stock), NeedImage(candidate)
    cases, failures, examples = 0, 0, []
    for case in vectors():
        a, b = (image.step(case) for image in images)
        cases += 1
        if a != b:
            failures += 1
            if len(examples) < 5:
                examples.append(list(case))
    return {"cases": cases, "failures": failures, "first_failures": examples}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--previous", type=Path)
    p.add_argument("--report", type=Path)
    a = p.parse_args()
    result = compare(a.stock, a.candidate)
    report = {"scope": "ARM64 core-control decisions with simulated time and locks",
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
