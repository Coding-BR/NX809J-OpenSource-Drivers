#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare sysfs power commands with mocked callbacks and kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_buffer_copy import BufferCopy, MEM, STACK, STUB, STOP, arm
from test_zte_tpd_static_config import put
from test_zte_tpd_dev_probe import TASK

KOBJ, PARENT, DEVICE, SYNA, INPUT = (MEM+n*0x1000 for n in range(8, 13))
RESUME, SUSPEND = STUB + 0xd00, STUB + 0xe00


class PowerStore(BufferCopy):
    extra_stubs = ("strncmp", "__stack_chk_fail")

    def __init__(self, path):
        super().__init__(path, 0, "syna_sysfs_pwr_store")
        self.uc.mem_map(TASK, 0x80000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(self.uc, TASK+0x710, "<Q", 0x12345678)
        for addr, name in ((RESUME, "resume"), (SUSPEND, "suspend")):
            put(self.uc, addr-4, "<II", 0x2a703c0b, 0xd65f03c0)
            self.stubs[addr] = name

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        if name == "_printk":
            result = 0
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name == "strncmp":
            a, b = bytes(uc.mem_read(x, z)), bytes(uc.mem_read(y, z))
            result = 0
            for c, d in zip(a, b):
                if c != d:
                    result = c - d
                    break
                if not c:
                    break
        elif name in ("resume", "suspend"):
            assert x == DEVICE
            self.calls.append(name)
            result = self.case["callback_result"]
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls = case, []
        uc.mem_write(KOBJ, bytes(0x5000))
        put(uc, KOBJ+0x18, "<Q", PARENT)
        put(uc, PARENT+0x18, "<Q", DEVICE)
        put(uc, DEVICE+0x98, "<Q", SYNA)
        put(uc, SYNA+0x582, "<B", case["connected"])
        put(uc, SYNA+0x6c0, "<Q", RESUME if case["resume"] else 0)
        put(uc, SYNA+0x6c8, "<Q", SUSPEND if case["suspend"] else 0)
        uc.mem_write(INPUT, case["input"].encode() + bytes(32))
        for reg, value in ((arm.UC_ARM64_REG_X0, KOBJ), (arm.UC_ARM64_REG_X1, 0),
                           (arm.UC_ARM64_REG_X2, INPUT), (arm.UC_ARM64_REG_X3, case["count"]),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=5000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return uc.reg_read(arm.UC_ARM64_REG_X0), self.calls.copy()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (PowerStore(path) for path in (a.stock, a.candidate))
    count, failures = 0, []
    for connected, resume, suspend, text, n, ret in itertools.product(
            (0, 1, 2, 3), (False, True), (False, True),
            ("", "resume", "resume\n", "resumed", "suspend", "suspend\n", "suspended", "other"),
            (0, 17, 0x80000001), (-5, 0, 1)):
        case = dict(connected=connected, resume=resume, suspend=suspend, input=text,
                    count=n, callback_result=ret)
        x, y = stock.run_case(case), candidate.run_case(case)
        count += 1
        if x != y:
            failures.append(dict(case=case, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          failures=failures[:3], device_access=False,
                          scope="Power command returns and callbacks with modeled services."), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
