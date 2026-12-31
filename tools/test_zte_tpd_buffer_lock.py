#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare buffer lock depth and kernel calls across all byte values."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_buffer_copy import BufferCopy, DST, DDATA, STACK, STOP, arm


class BufferLock(BufferCopy):
    def run_lock(self, depth, capacity, length, compare_return):
        uc = self.uc
        self.calls, self.devices, self.device_index, self.fail_alloc = [], (True,), 0, False
        uc.mem_write(DST, bytes([0x5a]) * 0x48)
        uc.mem_write(DST, struct.pack("<QII", DDATA, capacity, length))
        uc.mem_write(DST + 0x40, bytes([depth]))
        uc.reg_write(arm.UC_ARM64_REG_X0, DST)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0xfff0)
        uc.emu_start(self.start, STOP, count=5000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Lock operation did not return")
        result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff if compare_return else None
        return result, self.calls.copy(), bytes(uc.mem_read(DST, 0x48)).hex()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--operation", choices=("lock", "unlock", "unlock-second"), required=True)
    a = p.parse_args()
    stock_symbol = "syna_tcm_buf_lock" if a.operation == "lock" else "syna_tcm_buf_unlock"
    candidate_symbol = stock_symbol + ("_0" if a.operation == "unlock-second" else "")
    old = BufferLock(a.stock, int(a.operation == "unlock-second"), stock_symbol)
    new = BufferLock(a.candidate, 0, candidate_symbol)
    count, failed, examples = 0, 0, []
    for depth, (capacity, length) in itertools.product(range(256), ((0, 0), (16, 4), (4, 16), (0xffffffff, 0xffffffff))):
        x = old.run_lock(depth, capacity, length, a.operation == "lock")
        y = new.run_lock(depth, capacity, length, a.operation == "lock")
        count += 1
        if x != y:
            failed += 1
            if len(examples) < 5:
                examples.append({"depth": depth, "capacity": capacity, "length": length, "stock": x, "candidate": y})
    print(json.dumps({
        "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
        "case_count": count, "passed": count - failed, "match": not failed,
        "examples": examples, "device_access": False,
        "scope": a.operation + ", all lock-depth values with mocked mutexes and logging",
    }, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
