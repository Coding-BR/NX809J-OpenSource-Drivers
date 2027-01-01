#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare boot configuration reads using simulated allocation and flash."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_flash_caller import FlashCaller, TCM, BUF, OLD, NEW
from test_zte_tpd_buffer_copy import STACK, STOP, arm
from test_zte_tpd_static_config import put


class ReadBoot(FlashCaller):
    extra_stubs = ("syna_pal_mem_alloc", "syna_pal_mem_free", "syna_tcm_read_flash")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w, v = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(5))
        result = 0
        if name == "_printk":
            pass
        elif name == "syna_pal_mem_free":
            self.calls.append(("free", x))
        elif name == "syna_pal_mem_alloc":
            assert 0 < x <= 256
            self.calls.append(("alloc", x))
            result = 0 if self.case["fail"] else NEW
        elif name == "memset":
            assert z <= 256
            if z:
                uc.mem_write(x, bytes([y & 255])*z)
            result = x
        elif name == "syna_tcm_read_flash":
            assert x == TCM and w <= 256
            self.calls.append(("read", y & 0xffffffff, w & 0xffffffff, v & 0xffffffff))
            if self.case["read"] >= 0:
                uc.mem_write(z, bytes([0x5a])*w)
            result = self.case["read"]
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls = case, []
        uc.mem_write(TCM, bytes(0x400))
        uc.mem_write(BUF, bytes(0x98))
        uc.mem_write(OLD, bytes([0xcc])*256)
        uc.mem_write(NEW, bytes([0xcc])*256)
        put(uc, TCM+9, "<B", case["mode"])
        put(uc, TCM+0xe0, "<B", case["version"])
        put(uc, TCM+0xec, "<HH", case["start"], case["blocks"])
        put(uc, TCM+0xf0, "<HH", case["start"], case["blocks"])
        if "locations" in case:
            for off, location in zip((0xec, 0xf0), case["locations"]):
                put(uc, TCM+off, "<HH", *location)
        put(uc, BUF+0x20, "<Q", TCM+0xe0 if case["boot"] else 0)
        put(uc, BUF+0x2c, "<I", case["block"])
        put(uc, BUF+0x40, "<Q", OLD if case["capacity"] else 0)
        put(uc, BUF+0x48, "<I", case["capacity"])
        put(uc, BUF+0x4c, "<I", 7)
        args = (TCM if case["device"] else 0, BUF if case["access"] else 0,
                OLD+0x100 if case["buffer"] else 0, case["delay"])
        # The buffer descriptor must not overlap the emulated data allocation.
        desc = OLD+0x100
        if case["buffer"]:
            put(uc, desc, "<Q", OLD if case["capacity"] else 0)
            put(uc, desc+8, "<II", case["capacity"], 7)
        for i, val in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, val)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=20000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(BUF+0x34, 8)), bytes(uc.mem_read(desc, 16)),
                bytes(uc.mem_read(OLD, 64)), bytes(uc.mem_read(NEW, 64)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    old, new = (ReadBoot(path, "syna_tcm_read_flash_boot_config") for path in (a.stock, a.candidate))
    count = 0
    base = dict(mode=11, version=3, start=2, blocks=4, block=4, capacity=0,
                delay=100, fail=False, read=0, boot=True, device=True, access=True, buffer=True)
    for mode, version, start, blocks, block, cap, fail, read, delay in itertools.product(
            (1, 11), (0, 1, 2, 3, 4), (0, 2), (0, 4), (0, 4), (0, 8, 32),
            (False, True), (0, -5), (0, 100)):
        case = dict(base, mode=mode, version=version, start=start, blocks=blocks,
                    block=block, capacity=cap, fail=fail, read=read, delay=delay)
        x, y = old.run_case(case), new.run_case(case)
        assert x == y, (case, x[:4], y[:4])
        count += 1
    for change in (dict(access=False), dict(buffer=False)):
        case = dict(base, **change)
        assert old.run_case(case) == new.run_case(case)
        count += 1
    for change in (dict(boot=False), dict(device=False)):
        assert new.run_case(dict(base, **change))[0] == 0xffffff0f
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          safety_cases=2, scope="Mocked boot configuration reads and allocation. Missing boot or device is guarded."),
                     indent=2))


if __name__ == "__main__":
    main()
