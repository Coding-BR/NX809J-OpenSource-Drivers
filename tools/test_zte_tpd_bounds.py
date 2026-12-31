#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare signed and unsigned touch-test bounds on ARM64."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, put, DATA, OUTPUT
from test_zte_tpd_buffer_copy import arm, STACK, STOP


class Bound(StaticConfig):
    def run_bound(self, value, limit, alignment, row, column):
        uc = self.uc
        self.calls, self.trapped = [], False
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        put(uc, DATA + alignment, "<H", value)
        put(uc, OUTPUT + alignment, "<H", limit)
        for reg, val in ((arm.UC_ARM64_REG_X0, DATA + alignment),
                         (arm.UC_ARM64_REG_X1, OUTPUT + alignment),
                         (arm.UC_ARM64_REG_X2, column & 0xffffffff),
                         (arm.UC_ARM64_REG_X3, row & 0xffffffff),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Bound check did not return")
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    a = parser.parse_args()
    count, failed, examples = 0, 0, []
    for family, side in itertools.product(("0500", "0A00"), ("lower", "upper")):
        symbol = f"syna_tcm_testing_{family}_check_{side}_bound"
        old, new = [Bound(path, symbol) for path in (a.stock, a.candidate)]
        for case in itertools.product((0, 1, 0x1234, 0x7fff, 0x8000, 0xffff),
                (0, 1, 0x1234, 0x7fff, 0x8000, 0xffff), (0, 1, 2), (-1, 100), (0, 17)):
            x, y = old.run_bound(*case), new.run_bound(*case)
            count += 1
            if x != y:
                failed += 1
                if len(examples) < 5:
                    examples.append(dict(symbol=symbol, case=case, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          examples=examples, device_access=False,
                          scope="Signed and unsigned bounds, unaligned inputs and mocked logs"), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
