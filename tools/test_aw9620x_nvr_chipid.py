#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the candidate NVR chip ID gate against IDs observed in stock."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct

from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_aw9620x_reg_read_all_val import CODE, SERVICES, DATA, STACK, STOP, PRINT, STACK_FAIL, extract


def run(code, chip_id, error):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for loc, size in ((CODE, 0x1000), (SERVICES, 0x1000), (DATA, 0x4000),
                      (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(loc, size)
    uc.mem_write(CODE, code)
    for loc in (SERVICES, PRINT, STACK_FAIL):
        uc.mem_write(loc, struct.pack("<I", 0xd65f03c0))
    task, dev = DATA + 0x1000, DATA + 0x2000
    uc.mem_write(task + 0x710, struct.pack("<Q", 0x12345678))
    uc.reg_write(arm.UC_ARM64_REG_X0, dev)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    calls = []

    def hook(machine, pc, size, unused):
        word = int.from_bytes(machine.mem_read(pc, 4), "little")
        if word & ~31 == 0xd5384100:
            machine.reg_write(arm.UC_ARM64_REG_X0 + (word & 31), task)
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif pc == SERVICES:
            a, b, c = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            if a != dev:
                raise AssertionError("Unexpected device")
            calls.append(c & 0xffff)
            if not error:
                machine.mem_write(b, struct.pack("<I", chip_id))
            machine.reg_write(arm.UC_ARM64_REG_X0, error & 0xffffffff)
        elif pc == PRINT:
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == STACK_FAIL:
            raise AssertionError("Stack check failed")

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=2000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Function did not return")
    result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
    return [result, calls]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    code = extract(a.candidate, "aw9620x_check_nvr_chipid", ("aw9620x_reg_read_all_val",))
    valid = (0x20226203, 0x20226205, 0x20226208)
    rng = random.Random(9625)
    ids = list(valid) + [0, 0xffffffff] + [rng.getrandbits(32) for _ in range(128)]
    for chip_id in ids:
        for error in (0, -5):
            result = run(code, chip_id, error)
            expected = [0 if not error and chip_id in valid else 0xffffffff, [0x4190]]
            if result != expected:
                raise AssertionError(f"NVR gate mismatch: {chip_id=} {error=} {result=}")
    report = {"candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "compared_cases": len(ids) * 2, "accepted_ids": list(valid),
              "scope": "Candidate tested against IDs and NVR address observed in stock update_work; read service simulated."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
