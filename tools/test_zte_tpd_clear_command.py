#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare termination callback handling, including invalid CFI."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, put, TCM, CALLBACK
from test_zte_tpd_buffer_copy import arm, STACK, STOP


class ClearCommand(StaticConfig):
    def service(self, uc, pc, size, ctx):
        if pc == CALLBACK:
            self.calls.append(("terminate", uc.reg_read(arm.UC_ARM64_REG_X0)))
            uc.reg_write(arm.UC_ARM64_REG_X0, 123)
        else:
            super().service(uc, pc, size, ctx)

    def run_clear(self, present, callback, valid_cfi):
        uc = self.uc
        self.calls, self.trapped = [], False
        put(uc, CALLBACK - 4, "<I", 0x9b7e2760 if valid_cfi else 0)
        put(uc, TCM + 0x3a0, "<Q", CALLBACK if callback else 0)
        for reg, val in ((arm.UC_ARM64_REG_X0, TCM if present else 0),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=10000)
        if self.trapped:
            return "cfi_trap", self.calls.copy()
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Clear command did not return")
        return "returned", self.calls.copy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    a = parser.parse_args()
    old, new = [ClearCommand(path, "syna_tcm_clear_command_processing") for path in (a.stock, a.candidate)]
    cases = list(itertools.product((False, True), repeat=3))
    failures = [case for case in cases if old.run_clear(*case) != new.run_clear(*case)]
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=len(cases), passed=len(cases)-len(failures), match=not failures,
                          failures=failures, device_access=False,
                          scope="Mocked termination callback and CFI"), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
