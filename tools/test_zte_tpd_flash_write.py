#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare flash packet construction with a simulated message callback."""
import argparse
import hashlib
import itertools
import json
import struct
from pathlib import Path

from test_zte_tpd_flash_caller import FlashCaller, TCM, BUF, OLD, NEW, DEVICE
from test_zte_tpd_buffer_copy import STACK, STOP, STUB, arm
from test_zte_tpd_static_config import put

CALLBACK = STUB + 0x900
TRANSPORT = TCM + 0x600


class FlashWrite(FlashCaller):
    extra_stubs = ("__stack_chk_fail",)

    def __init__(self, path, symbol):
        super().__init__(path, symbol)
        self.stubs[CALLBACK] = "write_message"
        self.uc.mem_write(CALLBACK-4, struct.pack("<II", 0x24203a8e, 0xd65f03c0))

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w, v, u = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6))
        result = 0
        if name in ("_printk", "mutex_lock", "mutex_unlock"):
            pass
        elif name == "__stack_chk_fail":
            raise ValueError(name)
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
            assert x == TCM and y == 18 and z == NEW and v == 0 and w <= 256
            self.calls.append(("write", bytes(uc.mem_read(z, w)), u & 0xffffffff))
            result = -5 if self.case["fail_at"] == self.writes else 0
            self.writes += 1
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls, self.writes = case, [], 0
        uc.mem_write(TCM, bytes(0x400))
        uc.mem_write(BUF, bytes(0x98))
        uc.mem_write(OLD, bytes(range(256)))
        uc.mem_write(NEW, bytes([0xcc])*256)
        uc.mem_write(TRANSPORT, bytes(0x30))
        put(uc, TCM+9, "<B", 11)
        put(uc, TCM+0x48, "<Q", TRANSPORT)
        put(uc, TRANSPORT+0x14, "<B", case["flags"])
        put(uc, TCM+0x20c, "<I", 100)
        put(uc, TCM+0x398, "<Q", CALLBACK)
        put(uc, BUF+0x2c, "<I", case["block"])
        put(uc, BUF+0x30, "<I", case["maximum"])
        put(uc, BUF+0x40, "<Q", NEW if case["existing"] else 0)
        put(uc, BUF+0x48, "<I", case["capacity"] if case["existing"] else 0)
        args = (TCM, BUF, case["address"], OLD, case["length"], case["delay"])
        for i, val in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, val)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=30000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(BUF+0x40, 0x10)), bytes(uc.mem_read(BUF+0x80, 1)),
                bytes(uc.mem_read(BUF+0x90, 4)), bytes(uc.mem_read(NEW, 64)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    old, new = (FlashWrite(path, "syna_tcm_write_flash") for path in (a.stock, a.candidate))
    count = 0
    base = dict(block=4, maximum=16, length=20, address=8, delay=1000, flags=0,
                existing=False, capacity=32, managed=True, alloc_fail=False, fail_at=-1)
    for block, maximum, length, address, delay, flags, existing, fail_at in itertools.product(
            (1, 4, 8), (8, 16, 24), (0, 1, 8, 20, 32), (0, 8), (0, 1, 1000),
            (0, 1), (False, True), (-1, 0, 1)):
        case = dict(base, block=block, maximum=maximum, length=length, address=address,
                    delay=delay, flags=flags, existing=existing, fail_at=fail_at)
        x, y = old.run_case(case), new.run_case(case)
        assert x == y, (case, x[:5], y[:5])
        count += 1
    for change in (dict(managed=False), dict(alloc_fail=True), dict(existing=True, capacity=2)):
        case = dict(base, **change)
        x, y = old.run_case(case), new.run_case(case)
        assert x == y, (case, x[:5], y[:5])
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Mocked flash packets, chunking, delay and allocation failures. No device writes."),
                     indent=2))


if __name__ == "__main__":
    main()
