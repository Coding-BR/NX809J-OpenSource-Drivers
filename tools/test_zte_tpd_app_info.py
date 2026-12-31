#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare application information, response locking and CFI behavior."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, TCM, TRANSPORT, OUTPUT, DATA, CALLBACK, put
from test_zte_tpd_buffer_copy import arm, STACK, STOP


class AppInfo(StaticConfig):
    def service(self, uc, pc, size, ctx):
        if pc == CALLBACK:
            args = tuple(uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6))
            self.calls.append(("write_message", *args))
            uc.reg_write(arm.UC_ARM64_REG_X0, self.result & 0xffffffffffffffff)
        else:
            super().service(uc, pc, size, ctx)

    def run_app(self, present, mode, timeout, flags, result, payload, depth, output, cfi):
        source, length, capacity, status, old_status = payload
        uc = self.uc
        self.calls, self.trapped, self.result = [], False, result
        put(uc, CALLBACK-4, "<I", 0x24203a8e if cfi else 0)
        uc.mem_write(TCM, bytes(0x2400))
        uc.mem_write(TRANSPORT, bytes(0x40))
        uc.mem_write(OUTPUT, bytes([0xa5])*64)
        uc.mem_write(DATA, bytes(range(64)))
        put(uc, DATA+2, "<H", status)
        uc.mem_write(TCM+0xb0, bytes(range(48)))
        put(uc, TCM+0xb2, "<H", old_status)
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
            raise ValueError("Application information did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(TCM, 0x400)).hex(), bytes(uc.mem_read(OUTPUT, 64)).hex())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = [AppInfo(path, "syna_tcm_get_app_info") for path in (a.stock, a.candidate)]
    payloads = ((False, 0, 0, 0, 0), (False, 48, 48, 0, 0), (True, 0, 0, 0, 0),
                (True, 3, 3, 0xff, 2), (True, 48, 47, 0, 0),
                (True, 48, 48, 0, 2), (True, 64, 48, 0xff, 0), (True, 48, 64, 2, 0))
    cases = itertools.product((False, True), (0, 1, 2), (0, 10), (0, 1), (-5, 0, 7),
                              payloads, (0, 1, 255), (False, True), (False, True))
    count, failures = 0, []
    for case in cases:
        x, y = old.run_app(*case), new.run_app(*case)
        count += 1
        if x != y and len(failures) < 3:
            failures.append(dict(case=case, stock=x[:2], candidate=y[:2]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count if not failures else None, match=not failures,
                          failures=failures, device_access=False,
                          scope="Mocked command, CFI, response bounds, locks, status and output fields"), indent=2))
    if failures:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
