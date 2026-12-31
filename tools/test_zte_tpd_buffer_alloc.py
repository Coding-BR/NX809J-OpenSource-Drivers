#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare Synaptics buffer allocation with mocked ARM64 kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_buffer_copy import BufferCopy, DST, DDATA, ALLOC, STACK, STOP, arm


class BufferAlloc(BufferCopy):
    def run_alloc(self, capacity, size, has_data, length, devices, fail_alloc):
        uc = self.uc
        self.calls, self.devices, self.device_index, self.fail_alloc = [], devices, 0, fail_alloc
        uc.mem_write(DST, bytes(0x48))
        uc.mem_write(DST, struct.pack("<QII", DDATA if has_data else 0, capacity, length))
        uc.mem_write(DDATA, bytes([0xa5]) * 128)
        uc.mem_write(ALLOC, bytes([0x5a]) * 128)
        uc.reg_write(arm.UC_ARM64_REG_X0, DST)
        uc.reg_write(arm.UC_ARM64_REG_X1, size)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0xfff0)
        uc.emu_start(self.start, STOP, count=5000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Allocation did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                *(bytes(uc.mem_read(addr, n)).hex()
                  for addr, n in ((DST, 0x48), (DDATA, 128), (ALLOC, 128))))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--fixed", action="store_true", help="Compare the fixed 16-byte copy")
    args = p.parse_args()
    symbol = "syna_tcm_buf_alloc"
    old = BufferAlloc(args.stock, int(args.fixed), symbol)
    new = BufferAlloc(args.candidate, 0, symbol + ("_0" if args.fixed else ""))
    cases = itertools.product((0, 1, 4, 16, 32, 64),
                              (0, 1, 4, 16, 17, 32, 64, 0x7fffffff, 0xffffffff),
                              (False, True), (0, 3, 0xffffffff),
                              ((False, False), (False, True), (True, False), (True, True)),
                              (False, True))
    count, failed, examples = 0, 0, []
    for case in cases:
        capacity, size, has_data, _, _, fail = case
        requested = 16 if args.fixed else size
        # Invalid pointers with a nonempty reused allocation would fault.
        if not has_data and capacity and requested <= capacity:
            continue
        # Avoid large real memory operations in the emulator.
        if requested > 64 and not fail:
            continue
        x, y = old.run_alloc(*case), new.run_alloc(*case)
        count += 1
        if x != y:
            failed += 1
            if len(examples) < 5:
                examples.append({"case": case, "stock": x, "candidate": y})
    print(json.dumps({
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "case_count": count, "passed": count - failed, "match": not failed,
        "examples": examples, "device_access": False,
        "scope": "Fixed 16-byte allocation" if args.fixed else "Variable-size allocation",
    }, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
