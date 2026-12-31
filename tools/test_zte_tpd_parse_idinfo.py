#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare identification payload parsing with the original ARM64 function."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, TCM, DATA, put
from test_zte_tpd_buffer_copy import arm, STACK, STOP

class Parse(StaticConfig):
    def run_parse(self, present, source, length, capacity, seed):
        uc = self.uc
        self.calls, self.trapped = [], False
        uc.mem_write(TCM, bytes([0xa5]) * 0x100)
        uc.mem_write(DATA, bytes(range(64)))
        if seed == 1:
            put(uc, TCM+0xc, "<I", 0x15141312)
        elif seed == 2:
            uc.mem_write(TCM+0x80, bytes(range(48)))
        for reg, val in ((arm.UC_ARM64_REG_X0, TCM if present else 0),
                         (arm.UC_ARM64_REG_X1, DATA if source else 0),
                         (arm.UC_ARM64_REG_X2, capacity), (arm.UC_ARM64_REG_X3, length),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=5000)
        if self.trapped or uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Parse did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(TCM, 0x100)).hex(), bytes(uc.mem_read(DATA, 64)).hex())

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = [Parse(path, "syna_tcm_v1_parse_idinfo") for path in (a.stock, a.candidate)]
    cases = itertools.product((False, True), (0, 1, 2), (False, True),
                              (0, 1, 2, 17, 18, 19, 21, 47, 48, 49, 0xffffffff),
                              (0, 1, 17, 47, 48, 64, 0xffffffff))
    count, failed, examples = 0, 0, []
    for present, seed, source, length, capacity in cases:
        if not present and source and length:
            continue
        case = present, source, length, capacity, seed
        x, y = old.run_parse(*case), new.run_parse(*case)
        count += 1
        if x != y:
            failed += 1
            if len(examples) < 4:
                examples.append(dict(case=case, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          examples=examples, device_access=False,
                          scope="Mocked copy and logging, truncated identification, unaligned build ID and bounds"), indent=2))
    if failed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
