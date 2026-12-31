#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check selected flash-area dispatch paths with mocked services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_flash_caller import FlashCaller, TCM, BUF, OLD, NEW, DEVICE
from test_zte_tpd_buffer_copy import STACK, STOP, arm
from test_zte_tpd_static_config import put


class AreaCaller(FlashCaller):
    extra_stubs = ("syna_tcm_set_up_flash_access", "syna_tcm_switch_fw_mode",
                   "syna_tcm_read_flash_boot_cs_config", "syna_tcm_read_flash_mtp_config",
                   "syna_tcm_read_flash_boot_config", "syna_tcm_read_flash", "syna_tcm_get_partition_id_string",
                   "__mutex_init", "__stack_chk_fail")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w, v, u = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6))
        result = 0
        if name in ("_printk", "__mutex_init"):
            pass
        elif name == "__stack_chk_fail":
            raise ValueError("Stack check failed")
        elif name == "memset":
            assert z <= 0x1000
            uc.mem_write(x, bytes([y & 255])*z)
            result = x
        elif name == "syna_tcm_set_up_flash_access":
            assert x == TCM and y
            self.calls.append(("setup", z & 0xffffffff, w & 0xffffffff))
            result = self.case["setup"]
            if result >= 0:
                put(uc, TCM+9, "<B", 11)
                put(uc, y+0x20, "<Q", TCM+0xe0)
                put(uc, y+0x2c, "<I", 4)
        elif name in ("syna_tcm_read_flash_boot_cs_config", "syna_tcm_read_flash_mtp_config",
                      "syna_tcm_read_flash_boot_config"):
            assert x == TCM and z == BUF
            boot, = struct.unpack("<Q", uc.mem_read(y+0x20, 8))
            block, = struct.unpack("<I", uc.mem_read(y+0x2c, 4))
            self.calls.append(("read", name, boot, block, w & 0xffffffff, v & 0xffffffff, u & 0xffffffff))
            result = self.case["read"]
        elif name == "syna_tcm_read_flash":
            assert x == TCM and z in (OLD, NEW) and w <= 0x100
            self.calls.append(("read-flash", y & 0xffffffff, z, w & 0xffffffff, v & 0xffffffff))
            result = self.case["read"]
            if result >= 0:
                uc.mem_write(z, bytes(range(w)))
        elif name == "devm_kmalloc":
            assert x == DEVICE and y <= 0x100
            self.calls.append(("alloc", y, z & 0xffffffff))
            result = NEW
        elif name == "syna_tcm_switch_fw_mode":
            assert x == TCM
            self.calls.append(("switch", y & 255, z & 0xffffffff))
        elif name == "syna_tcm_get_partition_id_string":
            result = OLD
        elif name == "syna_request_managed_device":
            self.calls.append(("managed", self.case["managed"]))
            result = DEVICE if self.case["managed"] else 0
        elif name == "devm_kfree":
            self.calls.append(("free", x, y))
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls = case, []
        uc.mem_write(TCM, bytes(0x400))
        put(uc, TCM+9, "<B", case["mode"])
        put(uc, TCM+488, "<I", 100)
        put(uc, TCM+184, "<HH", 2, 8)
        uc.mem_write(BUF, bytes(0x48))
        for addr in (OLD, NEW):
            uc.mem_write(addr, bytes([0xcc])*0x100)
        if "capacity" in case:
            put(uc, BUF, "<QII", OLD, case["capacity"], 0)
        for i, val in enumerate((TCM if case["device"] else 0, case["partition"],
                                 BUF if case["buffer"] else 0, case["timeout"])):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, val)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=20000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Area read did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(BUF, 16)), bytes(uc.mem_read(OLD, 0x100)),
                bytes(uc.mem_read(NEW, 0x100)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (AreaCaller(path, "syna_tcm_read_flash_area") for path in (a.stock, a.candidate))
    count = 0
    for mode, partition, setup, read, managed, timeout in itertools.product(
            (1, 2, 11), (0, 6, 21, 23, 99), (-5, 0), (-5, 0), (False, True), (0, 100)):
        case = dict(mode=mode, partition=partition, setup=setup, read=read, managed=managed,
                    timeout=timeout, device=True, buffer=True)
        old, new = stock.run_case(case), candidate.run_case(case)
        assert old == new, (case, old, new)
        count += 1
    base = dict(mode=1, partition=6, setup=0, read=0, managed=True, timeout=0, device=True, buffer=True)
    for change in (dict(device=False), dict(buffer=False)):
        case = dict(base, **change)
        assert stock.run_case(case) == candidate.run_case(case)
        count += 1
    for mode, setup, read, managed, capacity, timeout in itertools.product(
            (1, 2, 11), (-5, 0), (-5, 0), (False, True), (0, 4, 16), (0, 100)):
        case = dict(mode=mode, partition=3, setup=setup, read=read, managed=managed,
                    timeout=timeout, device=True, buffer=True, capacity=capacity)
        old, new = stock.run_case(case), candidate.run_case(case)
        assert old == new, (case, old[:3], new[:3])
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Selected CS, MTP, boot, app and invalid dispatch paths. Lockdown and partition-table paths remain untested."),
                     indent=2))


if __name__ == "__main__":
    main()
