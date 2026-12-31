#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AW9620x diagnostic register collection with simulated I2C."""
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


def run(code, values, fail):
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
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    events, logged = [], []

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
                addresses = (0x1c00, 0x4744, 0x4444)
                if b not in addresses:
                    raise AssertionError("Unexpected read")
                events.append(["read", b])
                if len(events) != fail:
                    machine.mem_write(c, struct.pack("<I", values[addresses.index(b)]))
            machine.reg_write(arm.UC_ARM64_REG_X0, (-5 if len(events) == fail else 0) & 0xffffffff)
        elif pc == PRINT:
            logged.append([machine.reg_read(arm.UC_ARM64_REG_X0 + i) & 0xffffffff
                           for i in (5, 6, 7)])
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == STACK_FAIL:
            raise AssertionError("Stack check failed")

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=2000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Function did not return")
    result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
    return [result - (1 << 32) if result & (1 << 31) else result, events, logged]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    old, new = (extract(path, "aw9620x_get_err_info", NAMES) for path in (a.stock, a.candidate))
    rng = random.Random(9624)
    cases = []
    for _ in range(16):
        values = [rng.getrandbits(32) for _ in range(3)]
        for fail in range(6):
            before, after = run(old, values, fail), run(new, values, fail)
            events = [["write", 0xff20, 0x3c00f091], ["read", 0x1c00],
                      ["read", 0x4744], ["read", 0x4444], ["write", 0xff20, 0x3c00f011]]
            logged = [0 if fail == i + 2 else value for i, value in enumerate(values)]
            expected = [-5 if fail == 5 else 0, events, [logged]]
            if before != after or after != expected:
                raise AssertionError(f"Diagnostic mismatch: {before=} {after=} {expected=}")
            cases.append([values, fail])
    report = {"stock_sha256": STOCK_SHA,
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "compared_cases": len(cases),
              "case_inputs_sha256": hashlib.sha256(json.dumps(cases).encode()).hexdigest(),
              "scope": "I2C and log arguments simulated, including failures at each transfer."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
