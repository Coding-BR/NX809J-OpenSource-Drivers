#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare MTP configuration reads with mocked allocation and flash."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_flash_caller import FlashCaller, TCM, BUF, OLD, NEW, DEVICE
from test_zte_tpd_buffer_copy import STACK, STOP, arm
from test_zte_tpd_static_config import put


class MtpConfig(FlashCaller):
    def __init__(self, path):
        super().__init__(path, "syna_tcm_read_flash_mtp_config")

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
        elif name == "syna_request_managed_device":
            available = self.case["managed"][min(self.index, len(self.case["managed"])-1)]
            self.index += 1
            self.calls.append(("managed", available))
            result = DEVICE if available else 0
        elif name == "devm_kmalloc":
            assert x == DEVICE and 0 < y <= 256
            self.calls.append(("alloc", y, z & 0xffffffff))
            result = 0 if self.case["alloc_fail"] else NEW
        elif name == "devm_kfree":
            self.calls.append(("free", x, y))
        elif name == "syna_tcm_read_flash":
            assert x == TCM and w <= 256
            self.calls.append(("read", y & 0xffffffff, z, w & 0xffffffff, v & 0xffffffff))
            result = self.case["read"]
            if result >= 0 and w and z:
                uc.mem_write(z, bytes(range(w)))
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls, self.index = case, [], 0
        uc.mem_write(TCM, bytes(0x400))
        put(uc, TCM+9, "<B", case["mode"])
        put(uc, TCM+0xe0, "<B", case["version"])
        uc.mem_write(BUF, bytes(0x98))
        put(uc, BUF+0x20, "<Q", 0 if case.get("no_boot") else TCM+0xe0)
        put(uc, BUF+0x28, "<I", case["page"])
        put(uc, BUF+0x3c, "<I", 0x40)
        uc.mem_write(OLD, bytes([0xcc])*256)
        uc.mem_write(NEW, bytes([0xcc])*256)
        put(uc, OLD+0x300, "<QII", OLD if case["old"] else 0, case["capacity"], 3)
        output = OLD+0x300
        args = (TCM if case["device"] else 0, BUF if case["access"] else 0,
                output if case["buffer"] else 0, case["size"], 0x1234, case["delay"])
        for i, val in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, val)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=20000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(output, 16)), bytes(uc.mem_read(OLD, 256)),
                bytes(uc.mem_read(NEW, 256)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    old, new = (MtpConfig(path) for path in (a.stock, a.candidate))
    count = 0
    for mode, version, page, size, capacity, present, managed, fail, read in itertools.product(
            (1, 11), (1, 3), (0, 8, 16), (0, 1, 16, 32), (0, 16, 32),
            (False, True), ((True,), (False,), (True, False), (False, True)),
            (False, True), (-5, 0)):
        if not present and capacity:
            continue
        case = dict(mode=mode, version=version, page=page, size=size, capacity=capacity,
                    old=present, managed=managed, alloc_fail=fail, read=read, delay=7,
                    device=True, access=True, buffer=True)
        x, y = old.run_case(case), new.run_case(case)
        assert x == y, (case, x[:3], y[:3])
        count += 1
    base = dict(mode=11, version=3, page=8, size=8, capacity=0, old=False,
                managed=(True,), alloc_fail=False, read=0, delay=7,
                device=True, access=True, buffer=True)
    for change in (dict(access=False), dict(buffer=False)):
        case = dict(base, **change)
        assert old.run_case(case) == new.run_case(case)
        count += 1
    for present in (False, True):
        case = dict(base, size=0x80000000, old=present)
        assert old.run_case(case) == new.run_case(case)
        count += 1
    for change in (dict(device=False), dict(no_boot=True)):
        result, calls, *_ = new.run_case(dict(base, **change))
        assert result == 0xffffff0f and not calls
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          null_input_guard_cases=2,
                          scope="Mocked MTP configuration reads, allocation, version checks and errors. No physical access."),
                     indent=2))


if __name__ == "__main__":
    main()
