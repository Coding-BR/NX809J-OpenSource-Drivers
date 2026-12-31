#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare static configuration writes with mocked transport and CFI."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, TCM, TRANSPORT, OUTPUT, CALLBACK, STACK, STOP, arm, put


class SetConfig(StaticConfig):
    def __init__(self, path):
        super().__init__(path, "syna_tcm_set_static_config")

    def run_set(self, present, mode, delay, flags, required, length, output, result, valid_cfi=True):
        uc = self.uc
        self.calls, self.result, self.trapped = [], result, False
        put(uc, CALLBACK - 4, "<I", 0x24203a8e if valid_cfi else 0)
        uc.mem_write(TCM, bytes(0x2400))
        uc.mem_write(TRANSPORT, bytes(0x40))
        uc.mem_write(OUTPUT, bytes(range(64)))
        put(uc, TCM + 9, "<B", mode)
        put(uc, TCM + 0x48, "<Q", TRANSPORT)
        put(uc, TRANSPORT + 0x14, "<B", flags)
        put(uc, TCM + 0xb4, "<H", required)
        put(uc, TCM + 0x20c, "<I", 37)
        put(uc, TCM + 0x398, "<Q", CALLBACK)
        for reg, value in ((arm.UC_ARM64_REG_X0, TCM if present else 0),
                           (arm.UC_ARM64_REG_X1, OUTPUT if output else 0),
                           (arm.UC_ARM64_REG_X2, length), (arm.UC_ARM64_REG_X3, delay),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=10000)
        if self.trapped:
            return "cfi_trap", self.calls.copy()
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Static configuration write did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(TCM, 0x2400)).hex(), bytes(uc.mem_read(OUTPUT, 64)).hex())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = SetConfig(a.stock), SetConfig(a.candidate)
    cases = itertools.chain([(False, 1, 0, 0, 0, 0, False, 0),
                             (True, 1, 7, 1, 4, 4, True, 0, False)],
        ((True, *case) for case in itertools.product(
            (0, 1, 2), (0, 7), (0, 1), (0, 4, 16, 0xffff), (0, 4, 16, 0xffff, 0x10000),
            (False, True), (-5, 0, 7))))
    count, failed, examples = 0, 0, []
    for case in cases:
        x, y = old.run_set(*case), new.run_set(*case)
        count += 1
        if x != y:
            failed += 1
            if len(examples) < 5:
                examples.append(dict(case=case, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          examples=examples, device_access=False,
                          scope="Mocked command, CFI, input and logging"), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
