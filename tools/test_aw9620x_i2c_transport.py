#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AW9620x I2C transfers and test short-transfer handling."""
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

TRANSFER, SLEEP = SERVICES, SERVICES + 16


def run(code, read, reg, value, statuses):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for loc, size in ((CODE, 0x1000), (SERVICES, 0x1000), (DATA, 0x5000),
                      (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(loc, size)
    uc.mem_write(CODE, code)
    for loc in (TRANSFER, SLEEP, PRINT, STACK_FAIL):
        uc.mem_write(loc, struct.pack("<I", 0xd65f03c0))
    task, dev, client, adapter, output = (DATA + n * 0x1000 for n in range(5))
    uc.mem_write(task + 0x710, struct.pack("<Q", 0x12345678))
    uc.mem_write(dev + 0x28, struct.pack("<Q", client))
    uc.mem_write(dev + 0x30, struct.pack("<Q", dev))
    uc.mem_write(client + 2, struct.pack("<H", 0x12))
    uc.mem_write(client + 0x18, struct.pack("<Q", adapter))
    uc.mem_write(output, struct.pack("<I", 0xdeadbeef))
    for i, v in enumerate((dev, reg, output if read else value)):
        uc.reg_write(arm.UC_ARM64_REG_X0 + i, v)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    transfers, sleeps = [], []

    def hook(machine, pc, size, unused):
        word = int.from_bytes(machine.mem_read(pc, 4), "little")
        if word & ~31 == 0xd5384100:
            machine.reg_write(arm.UC_ARM64_REG_X0 + (word & 31), task)
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif pc == TRANSFER:
            a, msgs, count = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            if a != adapter or count != (2 if read else 1):
                raise AssertionError("Unexpected adapter or message count")
            desc = []
            for j in range(count):
                raw = bytes(machine.mem_read(msgs + 16 * j, 16))
                addr, flags, length = struct.unpack_from("<HHH", raw)
                buf, = struct.unpack_from("<Q", raw, 8)
                desc.append([addr, flags, length,
                             bytes(machine.mem_read(buf, length)).hex() if not flags else "read"])
                if read and j == 1:
                    read_buf = buf
            transfers.append(desc)
            status = statuses[min(len(transfers) - 1, len(statuses) - 1)]
            if read and status == 2:
                machine.mem_write(read_buf, struct.pack(">I", value))
            machine.reg_write(arm.UC_ARM64_REG_X0, status & 0xffffffff)
        elif pc == SLEEP:
            sleeps.append([machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3)])
        elif pc == PRINT:
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == STACK_FAIL:
            raise AssertionError("Stack check failed")

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=50000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Function did not return")
    result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
    return {"return": result - (1 << 32) if result & (1 << 31) else result,
            "output": int.from_bytes(uc.mem_read(output, 4), "little"),
            "transfers": transfers, "sleeps": sleeps}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    rng = random.Random(9626)
    cases, guarded = 0, 0
    for read in (False, True):
        function = "aw9620x_i2c_read" if read else "aw9620x_i2c_write"
        ext = {"i2c_transfer": TRANSFER, "usleep_range_state": SLEEP}
        old, new = (extract(path, function, (), ext) for path in (a.stock, a.candidate))
        success = 2 if read else 1
        for _ in range(16):
            reg, value = rng.getrandbits(16), rng.getrandbits(32)
            for failures in range(7):
                statuses = [-5] * failures + [success]
                before, after = run(old, read, reg, value, statuses), run(new, read, reg, value, statuses)
                count = min(failures + 1, 6)
                expected_msg = [[0x12, 0, 2 if read else 6,
                                 (reg.to_bytes(2, "big") + (b"" if read else value.to_bytes(4, "big"))).hex()]]
                if read:
                    expected_msg.append([0x12, 1, 4, "read"])
                expected = {"return": -1 if failures >= 6 else 0,
                            "output": value if read and failures < 6 else 0xdeadbeef,
                            "transfers": [expected_msg] * count,
                            "sleeps": [[2000, 3000, 2]] * min(failures, 6)}
                if before != after or after != expected:
                    raise AssertionError(f"Transfer mismatch: {read=} {failures=} {before=} {after=} {expected=}")
                cases += 1
            for short in range(success):
                before = run(old, read, reg, value, [short])
                after = run(new, read, reg, value, [short])
                if before["return"] != 0 or len(before["transfers"]) != 1:
                    raise AssertionError("Unexpected stock short-transfer behavior")
                if (after["return"] != -1 or len(after["transfers"]) != 6
                        or after["sleeps"] != [[2000, 3000, 2]] * 6
                        or after["output"] != 0xdeadbeef):
                    raise AssertionError("Short-transfer guard failed")
                recovered = run(new, read, reg, value, [short, success])
                if recovered["return"] != 0 or len(recovered["transfers"]) != 2:
                    raise AssertionError("Short-transfer retry failed")
                guarded += 2
    report = {"stock_sha256": STOCK_SHA,
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "compared_cases": cases, "candidate_short_transfer_cases": guarded,
              "scope": "I2C messages and delays simulated. Candidate retries incomplete transfers; stock accepts nonnegative counts."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
