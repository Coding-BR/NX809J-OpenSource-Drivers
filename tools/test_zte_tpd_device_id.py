#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare device ID substring checks with mocked strncmp and logging."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, DATA, OUTPUT
from test_zte_tpd_buffer_copy import arm, STACK, STOP
from test_zte_tpd_config_id import string


class DeviceId(StaticConfig):
    extra_stubs = StaticConfig.extra_stubs + ("strncmp",)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        if name == "strncmp":
            a = b = 0
            for i in range(min(n, 128)):
                a, b = bytes(uc.mem_read(x+i, 1))[0], bytes(uc.mem_read(y+i, 1))[0]
                if a != b or not a:
                    break
            else:
                if n > 128:
                    raise ValueError("Unterminated simulated string")
            self.calls.append((name, x, y, n))
            uc.reg_write(arm.UC_ARM64_REG_X0, (a-b) & 0xffffffff)
        elif name == "_printk":
            z = uc.reg_read(arm.UC_ARM64_REG_X3)
            self.calls.append((name, *(string(uc, v) for v in (x, y, n, z))))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        else:
            super().service(uc, pc, size, ctx)

    def run_id(self, present, limit_present, length, limit):
        uc = self.uc
        self.calls = []
        uc.mem_write(DATA, b"ABCDEFGHIJKLMNOP\0" + bytes(32))
        uc.mem_write(OUTPUT, limit + bytes(64-len(limit)))
        for reg, val in ((arm.UC_ARM64_REG_X0, DATA if present else 0),
                         (arm.UC_ARM64_REG_X1, OUTPUT if limit_present else 0),
                         (arm.UC_ARM64_REG_X2, length), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Device ID check did not return")
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = [DeviceId(path, "syna_tcm_testing_0001_check_device_id") for path in (a.stock, a.candidate)]
    cases = itertools.product((False, True), (False, True),
                (0, 1, 2, 4, 8, 15, 16, 17, 0xffffffff, 0x100000001),
                (b"\0", b"A\0", b"ABCD\0", b"EFGH\0", b"OP\0", b"ABCDEFGHIJKLMNOP\0", b"ZZ\0"))
    count, failures = 0, []
    for case in cases:
        x, y = old.run_id(*case), new.run_id(*case)
        count += 1
        if x != y and len(failures) < 5:
            failures.append(dict(case=repr(case), stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count if not failures else None, match=not failures,
                          failures=failures, device_access=False,
                          scope="Substring positions, length truncation, null inputs and mocked strncmp/logs"), indent=2))
    if failures:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
