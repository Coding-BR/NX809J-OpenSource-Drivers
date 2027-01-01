#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare firmware command dispatch using simulated firmware services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_buffer_copy import BufferCopy, MEM, STACK, STUB, STOP, arm
from test_zte_tpd_static_config import put
from test_zte_tpd_dev_probe import TASK

KOBJ, PARENT, DEVICE, SYNA, TCM, INPUT = (MEM+n*0x1000 for n in range(8, 14))
CALLBACK = STUB + 0xe00


class FirmwareStore(BufferCopy):
    extra_stubs = ("kstrtouint", "syna_dev_do_reflash", "__stack_chk_fail")

    def __init__(self, path):
        super().__init__(path, 0, "syna_sysfs_fw_update_store")
        self.uc.mem_map(TASK, 0x80000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(self.uc, TASK+0x710, "<Q", 0x12345678)
        put(self.uc, CALLBACK-4, "<II", 0xae20471c, 0xd65f03c0)
        self.stubs[CALLBACK] = "set_up_app_fw"

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        if name == "_printk":
            result = 0
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name == "kstrtouint":
            assert x == INPUT and y == 10
            self.calls.append("parse")
            result = -22 if self.case["parse_error"] else 0
            if not result:
                put(uc, z, "<I", self.case["value"])
        elif name == "syna_dev_do_reflash":
            assert x == SYNA and y == 1
            self.calls.append("reflash")
            result = self.case["reflash_result"]
        elif name == "set_up_app_fw":
            assert x == SYNA
            self.calls.append("setup")
            result = self.case["setup_result"]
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
        put(uc, SYNA, "<Q", TCM)
        put(uc, SYNA+0x582, "<B", case["connected"])
        put(uc, SYNA+0x6b8, "<Q", CALLBACK)
        put(uc, TCM+9, "<B", case["mode"])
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
    stock, candidate = (FirmwareStore(path) for path in (a.stock, a.candidate))
    count, failures = 0, []
    for connected, error, value, mode, ret, setup, n in itertools.product(
            (0, 1, 2, 3), (False, True), (0, 1, 0xffffffff), (0, 1, 11),
            (-5, 0, 1), (-5, 0), (17, 0x80000001)):
        case = dict(connected=connected, parse_error=error, value=value, mode=mode,
                    reflash_result=ret, setup_result=setup, count=n)
        x, y = stock.run_case(case), candidate.run_case(case)
        count += 1
        if x != y:
            failures.append(dict(case=case, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          failures=failures[:3], device_access=False,
                          scope="Firmware command dispatch with mocked services only."), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
