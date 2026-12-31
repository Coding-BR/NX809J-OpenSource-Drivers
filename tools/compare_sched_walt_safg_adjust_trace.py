#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare SAFG adjustment trace payloads with static keys enabled in emulation."""
import argparse
import json
import random
import struct
from pathlib import Path

from compare_sched_walt_safg_trace import TraceImage
from test_sched_walt_nbia_emulation import RING, STOCK_SHA256, digest

MASK = (1 << 64) - 1


def step(image, case):
    cpu, online, enabled, policy, pct, maximum, normal, stall, original = case
    uc = image.uc
    for name, value in (("safg_enable", enabled), ("safg_policy", policy),
                        ("safg_reduce_pct", pct), ("safg_reduce_maxutil_pct", maximum)):
        uc.mem_write(image.symbols[name], struct.pack("<I", value & 0xffffffff))
    uc.mem_write(RING + 0xa000 + 40, struct.pack("<I", 0))
    uc.mem_write(RING + 0xa000 + 0x10, struct.pack("<Q", 1))
    uc.mem_write(image.stubs["__cpu_online_mask"], struct.pack("<I", online))
    if "nr_cpu_ids" in image.stubs:
        uc.mem_write(image.stubs["nr_cpu_ids"], struct.pack("<I", 32))
    base = image.symbols["sau_normal_util"]
    for index in range(8):
        offset = RING + 0x40000 + index * 0x2000 - base
        uc.mem_write(RING + 0xf0000 + index * 8, struct.pack("<Q", offset))
    offset = struct.unpack("<Q", uc.mem_read(RING + 0xf0000 + cpu * 8, 8))[0]
    uc.mem_write(base + offset, struct.pack("<Q", normal))
    uc.mem_write(image.symbols["sau_stall_util"] + offset, struct.pack("<Q", stall))
    ptr = RING + 0x9000
    uc.mem_write(ptr, struct.pack("<Q", original))
    image.events = []
    result = image.call("safg_adjust_util", cpu, ptr) & 0xffffffff
    value = struct.unpack("<Q", uc.mem_read(ptr, 8))[0]
    events = []
    for name, args in image.events:
        if name != "safg_sau_adjust_util":
            raise ValueError("Unexpected trace event")
        args[-1] &= 0xffffffff
        events.append(args)
    return result, value, events


def compare(stock, candidate):
    images = TraceImage(stock), TraceImage(candidate)
    rng = random.Random(61223)
    report = {"cases": 4000, "trace_events": 0, "unused_return_differences": 0, "failures": []}
    for index in range(report["cases"]):
        case = (rng.randrange(8), rng.choice((0, 1, 1, 1)), rng.choice((0, 1, 1, 1)),
                rng.choice((-1, 0, 1, 2, 3, 4, 5, 6)),
                rng.choice((-1, 0, 1, 50, 90, 100, 150, 0x7fffffff)),
                rng.choice((-1, 0, 1, 50, 100, 150, 0x7fffffff)),
                rng.choice((0, 1, 500, 1023, 1024, 1025, MASK)),
                rng.choice((0, 1, 500, 1023, 1024, 1025, MASK)),
                rng.choice((0, 1, 512, 1024, 2048, 1 << 63, MASK)))
        a, b = (step(image, case) for image in images)
        report["trace_events"] += len(b[2])
        if a[0] != b[0]:
            report["unused_return_differences"] += 1
        if a[1:] != b[1:] or (a[0] != b[0] and not (case[1] and case[2] and a[0] == 0 and b[0] == case[0])):
            if len(report["failures"]) < 10:
                report["failures"].append({"case": index, "inputs": case, "stock": a, "candidate": b})
    report.update(stock_sha256=digest(stock), candidate_sha256=digest(candidate),
                  passed=not report["failures"],
                  scope="Trace arguments and output memory compared. Stock return is unused by walt_map_util_freq; "
                        "the trace path can leave zero in the return register. No device test.")
    return report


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
