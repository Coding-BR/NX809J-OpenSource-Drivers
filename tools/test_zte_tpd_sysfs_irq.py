#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare sysfs interrupt commands with modeled parser and hardware callbacks."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_buffer_copy import BufferCopy, MEM, STACK, STUB, STOP, arm
from test_zte_tpd_static_config import put
from test_zte_tpd_dev_probe import TASK

KOBJ, PARENT, DEVICE, SYNA, HW, INPUT = (MEM+n*0x1000 for n in range(8, 14))
CALLBACK = STUB + 0xe00


class IrqStore(BufferCopy):
    extra_stubs = ("kstrtouint", "__stack_chk_fail")

    def __init__(self, path):
        super().__init__(path, 0, "syna_sysfs_irq_en_store")
        self.uc.mem_map(TASK, 0x80000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(self.uc, TASK+0x710, "<Q", 0x12345678)
        put(self.uc, CALLBACK-4, "<II", 0x342e61b1, 0xd65f03c0)
        self.stubs[CALLBACK] = "enable_irq"

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        if name == "_printk":
            result = 0
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name == "kstrtouint":
            assert x == INPUT and y == 10
            result = -22 if self.case["parse_error"] else 0
            if not result:
                put(uc, z, "<I", self.case["enable"])
        elif name == "enable_irq":
            assert x == HW+8
            self.calls.append(y & 0xff)
            result = self.case["callback_result"]
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls = case, []
        uc.mem_write(KOBJ, bytes(0x6000))
        put(uc, KOBJ+0x18, "<Q", PARENT)
        put(uc, PARENT+0x18, "<Q", DEVICE)
        put(uc, DEVICE+0x98, "<Q", SYNA)
        put(uc, SYNA+0x270, "<Q", HW)
        put(uc, SYNA+0x582, "<B", case["connected"])
        put(uc, SYNA+0x57c, "<I", case["power"])
        put(uc, HW+0x40, "<Q", CALLBACK if case["callback"] else 0)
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
    stock, candidate = (IrqStore(path) for path in (a.stock, a.candidate))
    count, failures = 0, []
    for error, enable, connected, power, callback, n, ret in itertools.product(
            (False, True), (0, 1, 2, 0xffffffff), (0, 1, 2, 3), (0, 3),
            (False, True), (17, 0x80000001), (-5, 0, 1)):
        case = dict(parse_error=error, enable=enable, connected=connected, power=power,
                    callback=callback, count=n, callback_result=ret)
        x, y = stock.run_case(case), candidate.run_case(case)
        count += 1
        if x != y:
            failures.append(dict(case=case, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          failures=failures[:3], device_access=False,
                          scope="Interrupt command return and callback order with modeled services."), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
