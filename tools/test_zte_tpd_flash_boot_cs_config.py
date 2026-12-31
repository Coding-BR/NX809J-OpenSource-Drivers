#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare CS configuration reads and boot-record selection offline."""
import argparse
import hashlib
import itertools
import json
import struct
from pathlib import Path

from test_zte_tpd_flash_caller import FlashCaller, TCM, BUF, OLD, NEW, DEVICE
from test_zte_tpd_buffer_copy import MEM, STACK, STOP, arm
from test_zte_tpd_static_config import put

EXTRA, SOURCE = MEM+0x8000, MEM+0x9000


class CsConfig(FlashCaller):
    extra_stubs = FlashCaller.extra_stubs + ("syna_tcm_read_flash_boot_config",)

    def __init__(self, path):
        super().__init__(path, "syna_tcm_read_flash_boot_cs_config")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w, v = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(5))
        result = 0
        if name in ("_printk", "__mutex_init"):
            pass
        elif name == "__stack_chk_fail":
            raise ValueError(name)
        elif name == "memset":
            assert z <= 256
            if z:
                uc.mem_write(x, bytes([y & 255])*z)
            result = x
        elif name == "memcpy":
            assert z <= 256
            if z:
                uc.mem_write(x, bytes(uc.mem_read(y, z)))
            result = x
        elif name == "syna_request_managed_device":
            available = self.case["managed"][min(self.index, len(self.case["managed"])-1)]
            self.index += 1
            self.calls.append(("managed", available))
            result = DEVICE if available else 0
        elif name == "devm_kmalloc":
            assert x == DEVICE and 0 < y <= 256
            self.allocations += 1
            self.calls.append(("alloc", y, z & 0xffffffff))
            result = 0 if self.case["alloc_fail"] == self.allocations else (NEW if self.allocations == 1 else EXTRA)
        elif name == "devm_kfree":
            self.calls.append(("free", x, y))
        elif name == "syna_tcm_read_flash_boot_config":
            assert x == TCM and y == BUF
            self.calls.append(("boot", w & 0xffffffff))
            result = self.case["boot"]
            if self.case["source"]:
                put(uc, z, "<QII", SOURCE, self.case["length"], self.case["length"])
                data = bytearray([0x12]*256)
                if self.case["marker"] >= 0:
                    pos = self.case["length"] - 8 * (self.case["marker"] + 1)
                    data[pos+1] = 0x80
                uc.mem_write(SOURCE, bytes(data))
        elif name == "syna_tcm_read_flash":
            assert x == TCM and w <= 256
            self.calls.append(("read", y & 0xffffffff, z, w & 0xffffffff, v & 0xffffffff))
            result = self.case["read"]
            if result >= 0 and w:
                uc.mem_write(z, bytes(range(w)))
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls, self.index, self.allocations = case, [], 0, 0
        uc.mem_write(TCM, bytes(0x400))
        put(uc, TCM+9, "<B", case["mode"])
        info = bytearray(32)
        info[0] = case["version"]
        struct.pack_into("<H", info, 12, 0x123)
        struct.pack_into("<H", info, 16, 0x234)
        uc.mem_write(TCM+0xe0, bytes(info))
        uc.mem_write(BUF, bytes(0x98))
        put(uc, BUF+0x20, "<Q", TCM+0xe0)
        put(uc, BUF+0x2c, "<I", case["block"])
        for addr in (OLD, NEW, EXTRA, SOURCE):
            uc.mem_write(addr, bytes([0xcc])*256)
        output = OLD+0x300
        put(uc, output, "<QII", OLD if case["old"] else 0, case["capacity"], 3)
        args = (TCM if case["device"] else 0, BUF if case["access"] else 0,
                output if case["buffer"] else 0, case["size"], 0x15, 7)
        for i, val in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, val)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=30000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP, (case, hex(uc.reg_read(arm.UC_ARM64_REG_PC)), self.calls)
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(output, 16)),
                *(bytes(uc.mem_read(addr, 256)) for addr in (OLD, NEW, EXTRA, SOURCE)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    old, new = (CsConfig(path) for path in (a.stock, a.candidate))
    count = 0
    base = dict(mode=11, version=3, block=4, size=0, length=160, marker=0,
                old=False, capacity=0, managed=(True,), alloc_fail=0, boot=0,
                read=0, source=True, device=True, access=True, buffer=True)
    for version, size, capacity, present, failure, read in itertools.product(
            (1, 3), (0, 1, 8, 32), (0, 16, 64, 192), (False, True), (0, 1, 2), (-5, 0)):
        if not present and capacity:
            continue
        case = dict(base, version=version, size=size, capacity=capacity, old=present,
                    alloc_fail=failure, read=read)
        x, y = old.run_case(case), new.run_case(case)
        assert x == y, (case, x[:3], y[:3])
        count += 1
    for length, marker, boot in itertools.product((136, 144, 160, 192), (-1, 0, 1, 7, 15), (-5, 0)):
        case = dict(base, length=length, marker=marker, boot=boot)
        x, y = old.run_case(case), new.run_case(case)
        assert x == y, (case, x[:3], y[:3])
        count += 1
    for change in (dict(access=False), dict(buffer=False), dict(mode=1), dict(version=2)):
        case = dict(base, **change)
        assert old.run_case(case) == new.run_case(case)
        count += 1
    for present in (False, True):
        case = dict(base, size=0x80000000, old=present, capacity=16 if present else 0)
        assert old.run_case(case) == new.run_case(case)
        count += 1
    for change in (dict(device=False), dict(length=8), dict(source=False)):
        result, *_ = new.run_case(dict(base, **change))
        assert result in (0xffffff0f, 0xffffffea)
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          input_guard_cases=3,
                          scope="Mocked CS reads, boot record selection, allocation and failure paths. No physical access."),
                     indent=2))


if __name__ == "__main__":
    main()
