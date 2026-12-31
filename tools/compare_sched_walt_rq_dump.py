#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare WALT runqueue diagnostic output with stock in ARM64 emulation."""
import argparse
import json
import random
import struct
from pathlib import Path

from test_sched_walt_nbia_emulation import ARGS, RING, STOCK_SHA256, Image, UC_HOOK_CODE, arm, digest


class DumpImage(Image):
    def __init__(self, path):
        super().__init__(path)
        address = self.symbols["walt_task_dump"]

        def task_dump(uc, pc, size, data):
            self.tasks.append(uc.reg_read(ARGS[0]))
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))

        self.uc.hook_add(UC_HOOK_CODE, task_dump, begin=address, end=address)

    def step(self, cpu, rq_bytes, wrq_bytes, task_bytes):
        uc = self.uc
        rq = RING + 0x40000 + cpu * 0x2000
        wrq = rq - 0x10000
        task = RING + 0xb000 + cpu * 0x1000
        offset = rq - (self.symbols["walt_rq"] + 0x10000)
        uc.mem_write(RING + 0xf0000 + cpu * 8, struct.pack("<Q", offset))
        uc.mem_write(rq, rq_bytes)
        uc.mem_write(wrq, wrq_bytes)
        uc.mem_write(task, task_bytes)
        uc.mem_write(rq + 0xd10, struct.pack("<Q", task))
        uc.mem_write(rq + 0xe30, struct.pack("<I", cpu))
        uc.mem_write(task + 0x40, struct.pack("<I", 1))
        uc.mem_write(task + 0x910, b"test-task\0")
        self.logs, self.tasks = [], []
        self.call("walt_rq_dump", cpu)
        ref = struct.unpack("<I", uc.mem_read(task + 0x40, 4))[0]
        return self.logs[:], [value - task for value in self.tasks], ref


def compare(stock, candidate):
    images = DumpImage(stock), DumpImage(candidate)
    rng = random.Random(809)
    cases, failures = 0, []
    for index in range(128):
        cpu = index % 8
        rq = rng.randbytes(0x1000)
        wrq = rng.randbytes(0x1000)
        task = rng.randbytes(0x1000)
        a, b = (image.step(cpu, rq, wrq, task) for image in images)
        cases += 1
        # Stock retains a task reference for the anticipated panic. The
        # candidate releases it after the diagnostic call returns.
        if a[:2] != b[:2] or a[1] != [0] or a[2] != 2 or b[2] != 1:
            if len(failures) < 5:
                failures.append({"case": index, "logs_match": a[0] == b[0],
                                 "task_offsets": [a[1], b[1]], "references": [a[2], b[2]]})
    return {"stock_sha256": digest(stock), "candidate_sha256": digest(candidate),
            "cases": cases, "failures": failures, "passed": not failures,
            "scope": "Emulated diagnostic messages and task-dump argument for CPUs 0–7. "
                     "Stock retains one reference, candidate releases it. Task dump and printk are stubbed."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if digest(args.stock) != STOCK_SHA256:
        raise SystemExit("Unexpected stock hash")
    report = compare(args.stock, args.candidate)
    output = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.report:
        args.report.write_text(output)
    print(output, end="")
    raise SystemExit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
