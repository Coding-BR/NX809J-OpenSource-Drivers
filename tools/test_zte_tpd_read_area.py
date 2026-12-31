#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare flash area dispatch and lockdown extraction with mocked hardware."""
import argparse
import hashlib
import itertools
import json
import struct
from pathlib import Path

from test_zte_tpd_flash_caller import FlashCaller, TCM, BUF, OLD, NEW, DEVICE
from test_zte_tpd_buffer_copy import MEM, STACK, STOP, arm
from test_zte_tpd_static_config import put

SOURCE = MEM+0x9000


class ReadArea(FlashCaller):
    extra_stubs = FlashCaller.extra_stubs + (
        "syna_tcm_read_flash_boot_config", "syna_tcm_read_flash_boot_cs_config",
        "syna_tcm_read_flash_mtp_config", "syna_tcm_get_partition_id_string")

    def __init__(self, path):
        super().__init__(path, "syna_tcm_read_flash_area")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w, v, u = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6))
        result = 0
        if name in ("_printk", "__mutex_init", "syna_tcm_get_partition_id_string"):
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
            self.calls.append(("alloc", y, z & 0xffffffff))
            result = 0 if self.case["alloc_fail"] else NEW
        elif name == "devm_kfree":
            self.calls.append(("free", x, y))
        elif name == "syna_tcm_set_up_flash_access":
            assert x == TCM and y
            self.calls.append(("setup", z & 0xffffffff, w & 0xffffffff))
            result = self.case["setup"]
            if result >= 0:
                put(uc, y+0x20, "<Q", TCM+0xe0)
                put(uc, y+0x2c, "<I", self.case["block"])
                put(uc, TCM+9, "<B", self.case["after_mode"])
        elif name == "syna_tcm_switch_fw_mode":
            assert x == TCM
            self.calls.append(("switch", y & 255, z & 0xffffffff))
        elif name in ("syna_tcm_read_flash_boot_config",
                      "syna_tcm_read_flash_boot_cs_config", "syna_tcm_read_flash_mtp_config"):
            assert x == TCM and y and z
            if name == "syna_tcm_read_flash_boot_config":
                self.calls.append(("boot", w & 0xffffffff))
                result = self.case["boot"]
                if self.case["source"]:
                    length = self.case["length"]
                    put(uc, z, "<QII", SOURCE, length, length)
                    data = bytearray([0x12]*256)
                    marker = self.case["marker"]
                    if marker >= 0:
                        data[length-8*(marker+1)+1] = 0x80
                    uc.mem_write(SOURCE, bytes(data))
            else:
                self.calls.append((name, w & 0xffffffff, v & 0xffffffff, u & 0xffffffff))
                result = self.case["delegate"]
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
        self.case, self.calls, self.index = case, [], 0
        uc.mem_write(TCM, bytes(0x400))
        put(uc, TCM+9, "<B", case["mode"])
        put(uc, TCM+0x34, "<I", 0x12345678)
        put(uc, TCM+0x1e8, "<I", 100)
        put(uc, TCM+0xb8, "<HH", case["start"], case["size"])
        for addr in (OLD, NEW, SOURCE):
            uc.mem_write(addr, bytes([0xcc])*256)
        output = OLD+0x300
        put(uc, output, "<QII", OLD if case["old"] else 0, case["capacity"], 3)
        args = (TCM if case["device"] else 0, case["area"],
                output if case["buffer"] else 0, case["delay"])
        for i, val in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, val)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=30000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP, (case, hex(uc.reg_read(arm.UC_ARM64_REG_PC)))
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(output, 16)), bytes(uc.mem_read(TCM+0x34, 4)),
                *(bytes(uc.mem_read(addr, 256)) for addr in (OLD, NEW, SOURCE)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    old, new = (ReadArea(path) for path in (a.stock, a.candidate))
    count = 0
    base = dict(mode=2, after_mode=11, area=3, delay=7, setup=0, block=4,
                start=0x123, size=16, old=False, capacity=0, managed=(True,),
                alloc_fail=False, boot=0, delegate=0, read=0, source=True,
                length=160, marker=0, device=True, buffer=True)
    for area, mode, after, setup, delay, read, present, fail in itertools.product(
            (0, 3, 6, 21, 22, 23, 99), (1, 2, 11), (1, 11), (-5, 0),
            (0, 7), (-5, 0), (False, True), (False, True)):
        case = dict(base, area=area, mode=mode, after_mode=after, setup=setup, delay=delay,
                    read=read, old=present, capacity=64 if present else 0,
                    alloc_fail=fail, boot=read, delegate=read)
        x, y = old.run_case(case), new.run_case(case)
        assert x == y, (case, x[:4], y[:4])
        count += 1
    for length, marker, managed in itertools.product(
            (136, 144, 160, 192), (-1, 0, 1, 7, 15),
            ((True,), (False,), (True, False), (False, True))):
        case = dict(base, area=22, length=length, marker=marker, managed=managed)
        x, y = old.run_case(case), new.run_case(case)
        assert x == y, (case, x[:4], y[:4])
        count += 1
    for change in (dict(device=False), dict(buffer=False)):
        case = dict(base, **change)
        assert old.run_case(case) == new.run_case(case)
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Mocked area dispatch, mode restoration, app reads and lockdown records. No physical access."),
                     indent=2))


if __name__ == "__main__":
    main()
