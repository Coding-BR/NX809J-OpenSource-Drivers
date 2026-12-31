#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare flash block update sequencing with mocked flash and transport."""
import argparse
import hashlib
import itertools
import json
import struct
from pathlib import Path

from test_zte_tpd_flash_caller import FlashCaller, TCM, BUF, OLD, NEW, DEVICE
from test_zte_tpd_buffer_copy import STACK, STOP, STUB, arm
from test_zte_tpd_static_config import put

CALLBACK = STUB+0x900
TRANSPORT = TCM+0x600
PART = OLD+0x300
DATA = OLD+0x500


class UpdateBlock(FlashCaller):
    extra_stubs = ("syna_tcm_check_flash_block", "syna_tcm_write_flash",
                   "syna_tcm_get_partition_id_string", "__stack_chk_fail", "__fortify_panic")

    def __init__(self, path, symbol):
        super().__init__(path, symbol)
        self.stubs[CALLBACK] = "write_message"
        self.uc.mem_write(CALLBACK-4, struct.pack("<II", 0x24203a8e, 0xd65f03c0))

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w, v, u = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6))
        result = 0
        if name in ("_printk", "mutex_lock", "mutex_unlock", "syna_tcm_get_partition_id_string"):
            pass
        elif name in ("__stack_chk_fail", "__fortify_panic"):
            raise ValueError(name)
        elif name == "syna_tcm_check_flash_block":
            assert x == TCM and y == BUF and z == PART
            self.calls.append(("check",))
            result = self.case["check"]
        elif name == "syna_tcm_write_flash":
            assert x == TCM and y == BUF and w == DATA
            self.calls.append(("normal-write", z & 0xffffffff, v & 0xffffffff, u & 0xffffffff))
            result = self.case["normal"]
        elif name == "syna_request_managed_device":
            self.calls.append(("managed", self.case["managed"]))
            result = DEVICE if self.case["managed"] else 0
        elif name == "devm_kfree":
            assert x == DEVICE and y == NEW
            self.calls.append(("free",))
        elif name == "devm_kmalloc":
            assert x == DEVICE and 0 < y <= 256
            self.calls.append(("alloc", y))
            result = 0 if self.case["alloc_fail"] else NEW
        elif name in ("memcpy", "memset"):
            assert z <= 256
            if z:
                uc.mem_write(x, bytes(uc.mem_read(y, z)) if name == "memcpy"
                             else bytes([y & 255])*z)
            result = x
        elif name == "write_message":
            assert x == TCM and y in (17, 254) and v == 0 and w <= 256
            self.calls.append(("message", y, bytes(uc.mem_read(z, w)), u & 0xffffffff))
            result = -5 if self.case["fail_command"] == y else 0
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls = case, []
        uc.mem_write(TCM, bytes(0x400))
        uc.mem_write(BUF, bytes(0x98))
        uc.mem_write(PART, bytes(0x20))
        uc.mem_write(DATA, bytes(range(128)))
        uc.mem_write(NEW, bytes([0xcc])*256)
        uc.mem_write(TRANSPORT, bytes(0x30))
        put(uc, TCM+9, "<B", 11)
        put(uc, TCM+0x48, "<Q", TRANSPORT)
        put(uc, TRANSPORT+0x14, "<B", case["flags"])
        put(uc, TCM+0x20c, "<I", 100)
        put(uc, TCM+0x398, "<Q", CALLBACK)
        put(uc, BUF+0x28, "<I", case["page"])
        put(uc, BUF+0x2c, "<I", case["block"])
        put(uc, BUF+0x30, "<I", case["maximum"])
        put(uc, BUF+0x88, "<B", case["feature"])
        put(uc, BUF+0x40, "<Q", NEW if case["existing"] else 0)
        put(uc, BUF+0x48, "<I", 64 if case["existing"] else 0)
        put(uc, PART, "<B", 1)
        put(uc, PART+8, "<Q", DATA)
        put(uc, PART+0x10, "<I", case["length"])
        put(uc, PART+0x14, "<I", case["start"])
        put(uc, PART+0x18, "<B", 1)
        args = (TCM, BUF, PART, case["erase_delay"], case["write_delay"], case["optimized"])
        for i, val in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, val)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=50000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(BUF+0x40, 16)), bytes(uc.mem_read(BUF+0x80, 1)),
                bytes(uc.mem_read(BUF+0x90, 4)), bytes(uc.mem_read(NEW, 64)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    old, new = (UpdateBlock(path, "syna_tcm_update_flash_block") for path in (a.stock, a.candidate))
    count = 0
    base = dict(check=1, normal=0, flags=0, page=8, block=4, maximum=16, feature=1,
                length=20, start=8, erase_delay=1, write_delay=1000, optimized=0,
                existing=False, managed=True, alloc_fail=False, fail_command=-1)
    for optimized, feature, length, start, page, delay, failure in itertools.product(
            (0, 1), (0, 1), (1, 8, 20, 32), (0, 8, 12, 2048),
            (4, 8), (0, 1), (-1, 17, 254)):
        case = dict(base, optimized=optimized, feature=feature, length=length,
                    start=start, page=page, erase_delay=delay, fail_command=failure)
        x, y = old.run_case(case), new.run_case(case)
        assert x == y, (case, x[:5], y[:5])
        count += 1
    for change in (dict(check=0), dict(check=-5), dict(normal=-5),
                   dict(optimized=1, existing=True), dict(optimized=1, managed=False),
                   dict(optimized=1, alloc_fail=True)):
        case = dict(base, **change)
        x, y = old.run_case(case), new.run_case(case)
        assert x == y, (case, x[:5], y[:5])
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Mocked block eligibility, erase, normal and optimized write sequencing. No device writes."),
                     indent=2))


if __name__ == "__main__":
    main()
