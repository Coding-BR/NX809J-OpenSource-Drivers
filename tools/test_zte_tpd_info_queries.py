#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare boot information and feature queries with mocked transport."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, TCM, TRANSPORT, OUTPUT, DATA, CALLBACK, put
from test_zte_tpd_buffer_copy import arm, STACK, STOP


class Query(StaticConfig):
    def service(self, uc, pc, size, ctx):
        if pc == CALLBACK:
            args = tuple(uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6))
            self.calls.append(("write_message", *args))
            uc.reg_write(arm.UC_ARM64_REG_X0, self.result & 0xffffffffffffffff)
        else:
            super().service(uc, pc, size, ctx)

    def run_query(self, present, mode, timeout, flags, result, payload, depth, output, cfi):
        source, length, capacity = payload
        uc = self.uc
        self.calls, self.trapped, self.result = [], False, result
        put(uc, CALLBACK-4, "<I", 0x24203a8e if cfi else 0)
        uc.mem_write(TCM, bytes(0x2400))
        uc.mem_write(TRANSPORT, bytes(0x40))
        uc.mem_write(OUTPUT, bytes([0xa5])*64)
        uc.mem_write(DATA, bytes(range(64)))
        uc.mem_write(TCM+0xe0, bytes([0xa5])*32)
        put(uc, TCM+9, "<B", mode)
        put(uc, TCM+0x48, "<Q", TRANSPORT)
        put(uc, TRANSPORT+0x14, "<B", flags)
        put(uc, TCM+0x20c, "<I", 37)
        put(uc, TCM+0x398, "<Q", CALLBACK)
        put(uc, TCM+0x148, "<QII", DATA if source else 0, capacity, length)
        put(uc, TCM+0x188, "<B", depth)
        for reg, val in ((arm.UC_ARM64_REG_X0, TCM if present else 0),
                         (arm.UC_ARM64_REG_X1, OUTPUT if output else 0),
                         (arm.UC_ARM64_REG_X2, timeout), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=20000)
        if self.trapped:
            return "cfi_trap", self.calls.copy()
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Query did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(TCM, 0x400)).hex(), bytes(uc.mem_read(OUTPUT, 64)).hex())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    counts, failures = {}, []
    for symbol in ("syna_tcm_get_boot_info", "syna_tcm_get_features"):
        path = a.candidate
        old, new = [Query(p, symbol) for p in (a.stock, path)]
        payloads = ((False, 0, 0), (False, 48, 48), (True, 0, 0), (True, 3, 3),
                    (True, 48, 31), (True, 64, 64))
        cases = itertools.product((False, True), (0, 1, 0x0b), (0, 10), (0, 1), (-5, 0, 7),
                                  payloads, (0, 1, 255), (False, True), (False, True))
        count = 0
        for case in cases:
            x, y = old.run_query(*case), new.run_query(*case)
            count += 1
            if x != y and len(failures) < 3:
                failures.append(dict(symbol=symbol, case=case, stock=x[:2], candidate=y[:2]))
        counts[symbol] = count
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=sum(counts.values()), passed=sum(counts.values()) if not failures else None,
                          match=not failures, failures=failures, counts=counts, device_access=False,
                          scope="Mocked command, CFI, response bounds, locks and outputs"), indent=2))
    if failures:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
