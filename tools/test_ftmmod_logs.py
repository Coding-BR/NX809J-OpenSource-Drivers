#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ftmmod diagnostic formats and typed arguments in ARM64 emulation."""
import argparse
import hashlib
from itertools import product
import json
from pathlib import Path
import re
import struct

from test_ftmmod_emulation import Module, arm

CONVERSION = re.compile(rb"%(?:[0-9]+)?(?:ll|l)?[sdixXu%]")


class LoggedModule(Module):
    def service(self, uc, pc, size, ctx):
        if self.names[pc] == "_printk":
            fmt = self.string(self.x(0))
            values, reg = [], 1
            for spec in CONVERSION.findall(fmt):
                if spec == b"%%":
                    continue
                if reg < 8:
                    value = self.x(reg)
                else:
                    sp = uc.reg_read(arm.UC_ARM64_REG_SP)
                    value, = struct.unpack("<Q", uc.mem_read(sp + 8 * (reg - 8), 8))
                reg += 1
                if spec.endswith(b"s"):
                    values.append(self.string(value) if value else None)
                else:
                    values.append(value if b"l" in spec else value & 0xffffffff)
            self.logs.append((fmt, tuple(values)))
        return super().service(uc, pc, size, ctx)

    def logged(self, case):
        self.logs = []
        result = self.scenario(case)
        self.invoke("ftm_remove", 0)
        return result, self.logs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = LoggedModule(args.stock), LoggedModule(args.candidate)
    count = 0
    for node, ng, map_fail, group_fail, device_fail, driver_fail, qsee_fail, status in product(
            range(3), range(2), range(2), range(2), range(2), range(2), range(2),
            (0, 0x40000000, 0xc0000000, 0xffffffff)):
        case = dict(node=node, ng=ng, map_fail=map_fail, group_fail=group_fail,
                    device_fail=device_fail, driver_fail=driver_fail, qsee_fail=qsee_fail,
                    status=status, high=0x12345678, secboot=ng)
        a, b = stock.logged(case), candidate.logged(case)
        count += 1
        if a != b:
            diff = next((i for i, pair in enumerate(zip(a[1], b[1])) if pair[0] != pair[1]),
                        min(len(a[1]), len(b[1])))
            raise AssertionError((case, diff, a[1][diff:diff+1], b[1][diff:diff+1],
                                  len(a[1]), len(b[1]), a[0] == b[0]))
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": count, "mismatches": 0,
                      "limitations": ["Firmware and memory are mocked",
                                      "Real hardware and concurrency are unverified"]}, indent=2))


if __name__ == "__main__":
    main()
