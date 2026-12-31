#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare sysfs reset decisions with mocked kernel and hardware services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_buffer_copy import BufferCopy, MEM, STACK, STUB, STOP, arm
from test_zte_tpd_static_config import put
from test_zte_tpd_dev_probe import TASK

KOBJ, PARENT, DEVICE, SYNA, HW, TCM, INPUT = (MEM+n*0x1000 for n in range(8, 15))
CALLBACK = STUB + 0xe00


class ResetStore(BufferCopy):
    extra_stubs = ("kstrtouint", "syna_tcm_reset", "syna_tcm_get_event_data", "__stack_chk_fail")

    def __init__(self, path):
        super().__init__(path, 0, "syna_sysfs_reset_store")
        self.uc.mem_map(TASK, 0x80000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(self.uc, TASK+0x710, "<Q", 0x12345678)
        put(self.uc, CALLBACK-4, "<II", 0x2b3cba1b, 0xd65f03c0)
        self.stubs[CALLBACK] = "hw_reset"

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        result = 0
        if name == "_printk":
            pass
        elif name == "__stack_chk_fail":
            raise ValueError("Stack check failed")
        elif name == "kstrtouint":
            assert x == INPUT and y == 10
            self.calls.append((name, y))
            if self.case["parse_error"]:
                result = -22
            else:
                put(uc, z, "<I", self.case["option"])
        elif name == "hw_reset":
            assert x == HW
            self.calls.append((name, x))
        elif name == "syna_tcm_get_event_data":
            assert x == TCM and y and z == 0
            self.calls.append((name, x, z))
            result = self.case["event_result"]
        elif name == "syna_tcm_reset":
            self.calls.append((name, x, y & 0xffffffff))
            result = self.case["reset_result"]
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls = case, []
        uc.mem_write(KOBJ, bytes(0x7000))
        put(uc, KOBJ+0x18, "<Q", PARENT)
        put(uc, PARENT+0x18, "<Q", DEVICE)
        put(uc, DEVICE+0x98, "<Q", SYNA)
        put(uc, SYNA, "<Q", TCM)
        put(uc, SYNA+0x270, "<Q", HW)
        put(uc, SYNA+0x57c, "<I", case["power"])
        put(uc, SYNA+0x582, "<B", case["connected"])
        put(uc, HW+0xbc, "<B", case["irq"])
        put(uc, HW+0x188, "<Q", CALLBACK if case["callback"] else 0)
        put(uc, TCM+0x20c, "<I", 37)
        for reg, value in ((arm.UC_ARM64_REG_X0, KOBJ), (arm.UC_ARM64_REG_X1, 0),
                           (arm.UC_ARM64_REG_X2, INPUT), (arm.UC_ARM64_REG_X3, case["count"]),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=5000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Reset store did not return")
        return uc.reg_read(arm.UC_ARM64_REG_X0), self.calls.copy()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (ResetStore(path) for path in (a.stock, a.candidate))
    count = failed = 0
    examples = []
    for parse_error, option, connected, power, callback, irq, reset_result, size in itertools.product(
            (False, True), (0, 1, 2, 3, 0xffffffff), (0, 1, 2, 3), (0, 3, 4),
            (False, True), (0, 1, 2, 3), (-5, 0, 1), (0, 4096, 0x80000000, 0x100000003)):
        case = dict(parse_error=parse_error, option=option, connected=connected, power=power,
                    callback=callback, irq=irq, reset_result=reset_result, event_result=-5, count=size)
        old, new = stock.run_case(case), candidate.run_case(case)
        count += 1
        if old != new:
            failed += 1
            if len(examples) < 5:
                examples.append(dict(case=case, stock=old, candidate=new))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed, examples=examples,
                          device_access=False, scope="Mocked reset, event and hardware callbacks; no physical reset."),
                     indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
