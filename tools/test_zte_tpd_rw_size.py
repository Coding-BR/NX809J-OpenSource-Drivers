#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare transport size selection for TCM v1."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, TCM, put
from test_zte_tpd_buffer_copy import arm, STACK, STOP


class SizeCheck(StaticConfig):
    def run_size(self, present, protocol, identified, hostw, hostr, currentw, currentr, reqr, reqw):
        uc = self.uc
        self.calls = []
        uc.mem_write(TCM, bytes(0x100))
        put(uc, TCM+0x80, "<B", protocol)
        put(uc, TCM+0x96, "<H", identified)
        put(uc, TCM+0x38, "<IIII", currentw, currentr, hostw, hostr)
        for reg, val in ((arm.UC_ARM64_REG_X0, TCM if present else 0),
                         (arm.UC_ARM64_REG_X1, reqr), (arm.UC_ARM64_REG_X2, reqw),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Size selection did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(TCM, 0x100)).hex())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    counts, failures = {}, []
    for symbol in ("syna_tcm_v1_check_max_rw_size", "syna_tcm_v1_set_up_max_rw_size"):
        path = a.candidate
        old, new = [SizeCheck(p, symbol) for p in (a.stock, path)]
        base = itertools.product((False, True), (0, 1, 2), (0, 1, 32, 65535),
                                 (0, 1, 64, 0xffffffff), (0, 1, 64, 0xffffffff),
                                 (0, 7, 0xffffffff), (0, 7, 0xffffffff))
        requests = ((0, 0), (1, 64), (16, 1), (64, 16), (256, 256),
                    (0xffffffff, 0), (0xffffffff, 0xffffffff)) if "set_up" in symbol else ((0, 0),)
        count = 0
        for case in (x+y for x in base for y in requests):
            x, y = old.run_size(*case), new.run_size(*case)
            count += 1
            if x != y and len(failures) < 3:
                failures.append(dict(symbol=symbol, case=case, stock=x[:2], candidate=y[:2]))
        counts[symbol] = count
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=sum(counts.values()), passed=sum(counts.values()) if not failures else None,
                          match=not failures, failures=failures, counts=counts, device_access=False,
                          scope="Protocol validation, host limits and requested transfer sizes"), indent=2))
    if failures:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
