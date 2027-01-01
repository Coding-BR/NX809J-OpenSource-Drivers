#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare firmware request, update and release with modeled kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
from test_zte_tpd_static_config import StaticConfig, TCM, put, string_at
from test_zte_tpd_buffer_copy import arm, STACK, STOP

DEV, PLATFORM, FW, DATA = (TCM + n for n in (0x3000, 0x1000, 0x2000, 0x4000))

class Reflash(StaticConfig):
    extra_stubs = ("request_firmware", "release_firmware", "syna_tcm_do_fw_update", "__stack_chk_fail")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        a, b, c, d, e = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(5))
        result = 0
        if name == "request_firmware":
            self.calls.append((name, string_at(uc, b), c))
            if self.request_result >= 0:
                put(uc, a, "<Q", FW)
            result = self.request_result
        elif name == "syna_tcm_do_fw_update":
            self.calls.append((name, a, b, c & 0xffffffff, d & 0xffffffff, e & 1))
            result = self.update_result
        elif name == "release_firmware":
            self.calls.append((name, a))
        elif name == "_printk":
            fmt, fn = string_at(uc, a), string_at(uc, b)
            spec = re.findall(r"%[0-9]*[dsxX]", fmt)[1:]
            values = []
            for i, kind in enumerate(spec, 2):
                v = uc.reg_read(arm.UC_ARM64_REG_X0+i)
                values.append(string_at(uc, v) if kind.endswith("s") else v & 0xffffffff)
            self.calls.append((name, fmt, fn, tuple(values)))
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, present, mode, size, force, request, update):
        uc = self.uc
        self.calls, self.trapped = [], False
        self.request_result, self.update_result = request, update
        uc.mem_write(TCM, bytes(0x5000))
        put(uc, TCM, "<QQ", DEV, PLATFORM)
        put(uc, PLATFORM+0x70, "<Q", DATA)
        put(uc, DEV+9, "<B", mode)
        put(uc, FW, "<QQ", size, DATA)
        put(uc, STACK+0x1000+1808, "<Q", 0x123456789abcdef0)
        for reg, value in ((arm.UC_ARM64_REG_SP_EL0, STACK+0x1000),
                           (arm.UC_ARM64_REG_X0, TCM if present else 0),
                           (arm.UC_ARM64_REG_X1, force), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise AssertionError("Reflash did not return")
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    old, new = (Reflash(path, "syna_dev_do_reflash") for path in (a.stock, a.candidate))
    cases = [(False, 0, 0, 0, 0, 0)]
    cases.extend((True, *v) for v in itertools.product((1, 11, 255), (0, 1, 4096, 0xffffffff),
                                                         (0, 1), (-2, -12, 0), (-5, 0, 1)))
    failed, examples = 0, []
    for case in cases:
        x, y = old.run_case(*case), new.run_case(*case)
        if x != y:
            failed += 1
            if len(examples) < 3:
                examples.append(dict(case=case, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=len(cases), passed=len(cases)-failed, match=not failed,
                          examples=examples, device_access=False,
                          scope="Modeled firmware request, update and release. No firmware is loaded."), indent=2))
    if failed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
