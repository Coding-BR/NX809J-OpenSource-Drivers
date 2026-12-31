#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AW9620x ISP reads, including address selection and failures."""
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

NAMES = ("aw9620x_i2c_write", "aw9620x_check_isp_go_reg", "aw9620x_i2c_read")


def run(code, addr, value, fail_at):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for loc, size in ((CODE, 0x1000), (SERVICES, 0x1000), (DATA, 0x4000),
                      (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(loc, size)
    uc.mem_write(CODE, code)
    for loc in (SERVICES, SERVICES + 16, SERVICES + 32, PRINT, STACK_FAIL):
        uc.mem_write(loc, struct.pack("<I", 0xd65f03c0))
    task, dev, output = DATA + 0x1000, DATA + 0x2000, DATA + 0x3000
    uc.mem_write(task + 0x710, struct.pack("<Q", 0x12345678))
    uc.mem_write(output, struct.pack("<I", 0xdeadbeef))
    for i, v in enumerate((dev, output, addr)):
        uc.reg_write(arm.UC_ARM64_REG_X0 + i, v)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    events = []

    def hook(machine, pc, size, unused):
        word = int.from_bytes(machine.mem_read(pc, 4), "little")
        if word & ~31 == 0xd5384100:
            machine.reg_write(arm.UC_ARM64_REG_X0 + (word & 31), task)
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif pc in (SERVICES, SERVICES + 16, SERVICES + 32):
            a, b, c = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            if a != dev:
                raise AssertionError("Unexpected device")
            if pc == SERVICES:
                events.append(["write", b & 0xffff, c & 0xffffffff])
            elif pc == SERVICES + 16:
                events.append(["check"])
            else:
                if b != 0x470c or c != output:
                    raise AssertionError("Unexpected read")
                events.append(["read", b])
                if len(events) != fail_at:
                    machine.mem_write(c, struct.pack("<I", value))
            result = -5 if len(events) == fail_at else 0
            machine.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffff)
        elif pc == PRINT:
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == STACK_FAIL:
            raise AssertionError("Stack check failed")

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=1000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Function did not return")
    result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
    return {"return": result - (1 << 32) if result & (1 << 31) else result,
            "events": events, "output": int.from_bytes(uc.mem_read(output, 4), "little")}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    old, new = (extract(path, "aw9620x_reg_read_val", NAMES)
                for path in (a.stock, a.candidate))
    rng = random.Random(9622)
    cases = []
    addresses = [0, 0x3fff, 0x4000, 0x7fff, 0x8000, 0xffff, 0x7fc, 0x3ff8, 0x3ffc, 0x4190]
    addresses += [rng.getrandbits(16) for _ in range(54)]
    for addr in addresses:
        value = rng.getrandbits(32)
        for fail in range(6):
            before, after = run(old, addr, value, fail), run(new, addr, value, fail)
            events = [["write", 0x4704, addr], ["write", 0x4710, 0x23 if addr & 0xc000 else 3],
                      ["write", 0x4714, 1], ["check"], ["read", 0x470c]]
            expected = {"return": -1 if 1 <= fail <= 5 else 0,
                        "events": events[:fail] if 1 <= fail <= 5 else events,
                        "output": 0xdeadbeef if 1 <= fail <= 5 else value}
            if before != after or after != expected:
                raise AssertionError(f"ISP read mismatch: {before=} {after=} {expected=}")
            cases.append([addr, value, fail])
    report = {"stock_sha256": STOCK_SHA,
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "compared_cases": len(cases),
              "case_inputs_sha256": hashlib.sha256(json.dumps(cases).encode()).hexdigest(),
              "scope": "I2C, ISP completion and logging simulated. No physical sensor was tested."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
