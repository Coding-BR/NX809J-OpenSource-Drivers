#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AW9620x trim recovery using simulated I2C."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct

from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_aw9620x_reg_read_all_val import (
    CODE, SERVICES, DATA, STACK, STOP, PRINT, STACK_FAIL, STOCK_SHA, extract,
)

NAMES = ("aw9620x_i2c_write", "aw9620x_i2c_read")


def run(code, initial, trim, fail):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for loc, size in ((CODE, 0x1000), (SERVICES, 0x1000), (DATA, 0x4000),
                      (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(loc, size)
    uc.mem_write(CODE, code)
    for loc in (SERVICES, SERVICES + 16, PRINT, STACK_FAIL):
        uc.mem_write(loc, struct.pack("<I", 0xd65f03c0))
    task, dev = DATA + 0x1000, DATA + 0x2000
    uc.mem_write(task + 0x710, struct.pack("<Q", 0x12345678))
    uc.reg_write(arm.UC_ARM64_REG_X0, dev)
    uc.reg_write(arm.UC_ARM64_REG_X1, initial)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    events = []

    def hook(machine, pc, size, unused):
        word = int.from_bytes(machine.mem_read(pc, 4), "little")
        if word & ~31 == 0xd5384100:
            machine.reg_write(arm.UC_ARM64_REG_X0 + (word & 31), task)
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif pc in (SERVICES, SERVICES + 16):
            a, b, c = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            if a != dev:
                raise AssertionError("Unexpected device")
            if pc == SERVICES:
                events.append(["write", b & 0xffff, c & 0xffffffff])
            else:
                events.append(["read", b & 0xffff])
                if len(events) != fail:
                    machine.mem_write(c, struct.pack("<I", trim))
            machine.reg_write(arm.UC_ARM64_REG_X0, (-5 if len(events) == fail else 0) & 0xffffffff)
        elif pc == PRINT:
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == STACK_FAIL:
            raise AssertionError("Stack check failed")

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=2000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Function did not return")
    result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
    return {"return": result - (1 << 32) if result & (1 << 31) else result, "events": events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    old, new = (extract(path, "aw9620x_recover_fun", NAMES) for path in (a.stock, a.candidate))
    rng = random.Random(9623)
    trims = [0, 1, 0x12345678, 0xff000000, 0xffabcdef, 0xffffffff]
    trims += [rng.getrandbits(32) for _ in range(32)]
    cases, guarded = [], 0
    for initial in (0, 1):
        for trim in trims:
            updated = trim & 0xffffff if trim >> 24 == 0xff or not initial else trim
            sequence = [["write", 0xff20, 0x3c00ffff], ["read", 0x4744]]
            if updated != trim:
                sequence.append(["write", 0x4744, updated])
            sequence.append(["write", 0xff20, 0x3c00f011])
            for fail in range(len(sequence) + 1):
                before, after = run(old, initial, trim, fail), run(new, initial, trim, fail)
                expected_events = sequence[:fail] if fail in (1, 2) else sequence
                expected_return = -1 if fail else 0
                if after != {"return": expected_return, "events": expected_events}:
                    raise AssertionError(f"Unexpected candidate recovery: {after=}")
                trim_failure = updated != trim and fail == 3
                if trim_failure:
                    if before != {"return": 0, "events": expected_events}:
                        raise AssertionError(f"Unexpected stock trim error: {before=}")
                    guarded += 1
                elif before != after:
                    raise AssertionError(f"Recovery mismatch: {initial=} {trim=} {fail=} {before=} {after=}")
                cases.append([initial, trim, fail])
    report = {"stock_sha256": STOCK_SHA,
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "compared_cases": len(cases), "trim_write_error_propagated_cases": guarded,
              "case_inputs_sha256": hashlib.sha256(json.dumps(cases).encode()).hexdigest(),
              "scope": "I2C and logs simulated. Candidate reports trim write errors after attempting close."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
