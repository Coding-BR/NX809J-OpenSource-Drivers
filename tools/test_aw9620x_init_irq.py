#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AW9620x initialization IRQ polling with simulated I2C and sleep."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_aw9620x_reg_read_all_val import (
    CODE, SERVICES, DATA, STACK, STOP, PRINT, STACK_FAIL, STOCK_SHA, extract,
)

SLEEP = SERVICES + 32


def run(code, ready_after, error_at):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for loc, size in ((CODE, 0x1000), (SERVICES, 0x1000), (DATA, 0x4000),
                      (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(loc, size)
    uc.mem_write(CODE, code)
    for loc in (SERVICES, SLEEP, PRINT, STACK_FAIL):
        uc.mem_write(loc, struct.pack("<I", 0xd65f03c0))
    task, dev = DATA + 0x1000, DATA + 0x2000
    uc.mem_write(task + 0x710, struct.pack("<Q", 0x12345678))
    uc.reg_write(arm.UC_ARM64_REG_X0, dev)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    reads, sleeps = 0, []

    def hook(machine, pc, size, unused):
        nonlocal reads
        word = int.from_bytes(machine.mem_read(pc, 4), "little")
        if word & ~31 == 0xd5384100:
            machine.reg_write(arm.UC_ARM64_REG_X0 + (word & 31), task)
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif pc == SERVICES:
            a, b, c = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            if a != dev or b != 0x4410:
                raise AssertionError("Unexpected IRQ read")
            reads += 1
            if reads != error_at:
                machine.mem_write(c, struct.pack("<I", 1 if ready_after is not None and reads > ready_after else 2))
            machine.reg_write(arm.UC_ARM64_REG_X0, 0xfffffffb if reads == error_at else 0)
        elif pc == SLEEP:
            sleeps.append([machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3)])
        elif pc == PRINT:
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == STACK_FAIL:
            raise AssertionError("Stack check failed")

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=100000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Function did not return")
    result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
    return [result - (1 << 32) if result & (1 << 31) else result, reads, sleeps]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    old, new = (extract(path, "aw9620x_read_init_over_irq", ("aw9620x_i2c_read",),
                        {"usleep_range_state": SLEEP}) for path in (a.stock, a.candidate))
    cases = [(n, None) for n in (0, 1, 2, 99, 100, 101, None)]
    cases += [(None, n) for n in (1, 2, 50, 100, 101)]
    for ready, error in cases:
        before, after = run(old, ready, error), run(new, ready, error)
        if error is not None:
            expected = [-1, error, [[1000, 1010, 2]] * (error - 1)]
        elif ready is None or ready > 100:
            expected = [-3, 101, [[1000, 1010, 2]] * 101]
        else:
            expected = [0, ready + 1, [[1000, 1010, 2]] * ready]
        if before != after or after != expected:
            raise AssertionError(f"IRQ polling mismatch: {ready=} {error=} {before=} {after=} {expected=}")
    report = {"stock_sha256": STOCK_SHA,
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "compared_cases": len(cases), "cases": cases,
              "scope": "I2C, sleep ranges and logging simulated; no physical IRQ tested."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
