#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare stock sleep injection and the guarded candidate in ARM64 emulation."""
import argparse
import itertools
import json
import random
import struct
from pathlib import Path

from test_sched_walt_nbia_emulation import ARGS, RING, STOCK_SHA256, Image, arm, digest

MASK = (1 << 64) - 1
LOCK_CALLS = ("raw_spin_rq_lock_nested", "update_rq_clock", "raw_spin_rq_unlock")
SLEEP_CALL = ("usleep_range_state", (250, 250, 1))


class SleepImage(Image):
    def stub(self, uc, pc, external):
        name = external.get(pc)
        if name in (*LOCK_CALLS, "usleep_range_state"):
            if name == "usleep_range_state":
                args = tuple(uc.reg_read(r) for r in ARGS[:3])
            else:
                args = (uc.reg_read(ARGS[0]) - (RING + 0x40000),)
                if name == "raw_spin_rq_lock_nested":
                    args += (uc.reg_read(ARGS[1]) & 0xffffffff,)
            self.calls.append((name, args))
            uc.reg_write(ARGS[0], 0)
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
        else:
            super().stub(uc, pc, external)

    def step(self, case):
        force, clock, ts, sleep, frame, window = case
        uc, rq, wts = self.uc, RING + 0x40000, RING + 0xb000
        self.calls = []
        uc.mem_write(RING + 0xa000 + 40, struct.pack("<I", 0))
        offset = rq - (self.symbols["walt_rq"] + 0x10000)
        uc.mem_write(RING + 0xf0000, struct.pack("<Q", offset))
        for name, fmt, value in (("sysctl_force_frequent_yielder", "<I", force),
                                 ("frame_size_ns", "<Q", frame), ("sched_ravg_window", "<I", window),
                                 ("total_sleep_cnt", "<I", 4)):
            uc.mem_write(self.symbols[name], struct.pack(fmt, value))
        yield_count = self.symbols["walt_yield_to_sleep"] + offset
        uc.mem_write(yield_count, struct.pack("<I", 5))
        uc.mem_write(rq + 0xd48, struct.pack("<Q", clock))
        uc.mem_write(rq + 0xd40, struct.pack("<I", 7))
        uc.mem_write(rq + 0xde0, struct.pack("<Q", 0))
        uc.mem_write(wts + 0x182, b"\x03")
        uc.mem_write(wts + 0x190, struct.pack("<QQ", ts, sleep))
        self.call("inject_sleep", wts)

        def read(fmt, address, size):
            return struct.unpack(fmt, uc.mem_read(address, size))[0]

        new_ts, new_sleep = struct.unpack("<QQ", uc.mem_read(wts + 0x190, 16))
        return (read("<B", wts + 0x182, 1), new_ts, new_sleep,
                read("<I", self.symbols["total_sleep_cnt"], 4), read("<I", yield_count, 4),
                read("<I", rq + 0xd40, 4), self.calls[:])


def expected(case, guarded):
    force, clock, ts, sleep, frame, window = case
    flag, total, count, rq_flags, calls = 3, 4, 5, 7, []
    if force:
        calls.extend([(LOCK_CALLS[0], (0, 0)), (LOCK_CALLS[1], (0,)), (LOCK_CALLS[2], (0,))])
        rq_flags &= 3
        if clock > ((ts + 1000000) & MASK):
            if not frame:
                frame = 8333333 if window <= 8000000 else 11111111 if window == 12000000 else 16666667 if window >= 16000000 else 0
            delta = (clock - ts) & MASK
            sleep = 0
            if frame > delta:
                remaining = frame - delta
                if not guarded or remaining > 300000:
                    sleep = ((remaining - 300000) & MASK) // 1000
        ts = clock
    if not force or sleep >= 250:
        flag |= 0x80
        total += 1
        count += 1
        calls.append(SLEEP_CALL)
        if force:
            sleep = (sleep - 250) & MASK
    return flag, ts, sleep, total, count, rq_flags, calls


def vectors():
    # Exercise both sides of the frame, headroom, sleep and timestamp boundaries.
    for frame in (0, 1, 300000, 550000, 8333333, 11111111, 16666667):
        for delta in (0, 999999, 1000000, 1000001, max(frame - 550000, 0),
                      max(frame - 300001, 0), max(frame - 300000, 0),
                      max(frame - 299999, 0), max(frame - 1, 0), frame, frame + 1, MASK):
            for window in (8000000, 12000000, 14000000, 16000000):
                for force, sleep in ((0, 0), (1, 0), (1, 249), (1, 250)):
                    yield force, (1000000000 + delta) & MASK, 1000000000, sleep, frame, window
    rng = random.Random(809)
    for _ in range(1000):
        ts = rng.choice((0, 100, 1000000000, MASK - 1000000, MASK - 1))
        delta = rng.choice((0, 1, 1000000, 8000000, 16000000, MASK, rng.getrandbits(64)))
        yield (rng.randrange(2), (ts + delta) & MASK, ts, rng.choice((0, 249, 250, 999)),
               rng.choice((0, 8000000, 11000000, 16666667, MASK)),
               rng.choice((0, 8000000, 12000000, 16000000)))


def compare(stock, candidate):
    images = SleepImage(stock), SleepImage(candidate)
    cases, guarded_differences, failures = 0, 0, []
    for index, case in enumerate(vectors()):
        a, b = (image.step(case) for image in images)
        stock_expected, candidate_expected = expected(case, False), expected(case, True)
        cases += 1
        guarded_differences += int(a != b)
        if a != stock_expected or b != candidate_expected:
            if len(failures) < 10:
                failures.append({"case": index, "inputs": case, "stock_matches_model": a == stock_expected,
                                 "candidate_matches_model": b == candidate_expected})
    return {"stock_sha256": digest(stock), "candidate_sha256": digest(candidate), "cases": cases,
            "guarded_differences": guarded_differences, "failures": failures, "passed": not failures,
            "scope": "ARM64 state and stubbed lock, clock and sleep calls. Candidate avoids unsigned "
                     "underflow and addition wrap in frame headroom calculation. No device test."}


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
