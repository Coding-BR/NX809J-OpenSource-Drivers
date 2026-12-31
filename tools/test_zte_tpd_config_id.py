#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare configuration ID comparisons and logs with stock ARM64."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, DATA, OUTPUT
from test_zte_tpd_buffer_copy import arm, STACK, STOP


def string(uc, addr):
    result = bytearray()
    for i in range(256):
        b = bytes(uc.mem_read(addr + i, 1))[0]
        if not b:
            return result.decode("ascii")
        result.append(b)
    raise ValueError("Unterminated string")


class ConfigId(StaticConfig):
    def service(self, uc, pc, size, ctx):
        if self.stubs[pc] != "_printk":
            return super().service(uc, pc, size, ctx)
        args = [uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(4)]
        self.calls.append(tuple(string(uc, addr) for addr in args))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def run_id(self, present, limit_present, size, mismatch):
        uc = self.uc
        self.calls = []
        first = b"ABCDEFGHIJKLMNOP\0"
        second = bytearray(first)
        if mismatch >= 0:
            second[mismatch] = ord("x")
        uc.mem_write(DATA, first)
        uc.mem_write(OUTPUT, bytes(second))
        for reg, val in ((arm.UC_ARM64_REG_X0, DATA if present else 0),
                         (arm.UC_ARM64_REG_X1, OUTPUT if limit_present else 0),
                         (arm.UC_ARM64_REG_X2, size & 0xffffffff),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Config ID check did not return")
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = [ConfigId(path, "syna_tcm_testing_0002_check_config_id") for path in (a.stock, a.candidate)]
    cases = list(itertools.product((False, True), (False, True), (-5, -1, 0, 1, 4, 15),
                                   (-1, 0, 1, 4, 15)))
    failures = []
    for case in cases:
        x, y = old.run_id(*case), new.run_id(*case)
        if x != y:
            failures.append(dict(case=case, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=len(cases), passed=len(cases)-len(failures), match=not failures,
                          failures=failures[:5], device_access=False,
                          scope="Inclusive length, null pointers, mismatches and mocked log strings"), indent=2))
    if failures:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
