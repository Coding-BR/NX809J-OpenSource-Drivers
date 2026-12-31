#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare CS and MTP read callers with mocked flash access and buffers."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_flash_caller import FlashCaller, TCM, OLD, NEW, DEVICE, TASK
from test_zte_tpd_buffer_copy import STACK, STOP, arm
from test_zte_tpd_static_config import put


class ConfigReader(FlashCaller):
    extra_stubs = ("syna_tcm_set_up_flash_access", "syna_tcm_switch_fw_mode",
                   "syna_tcm_read_flash_boot_cs_config", "syna_tcm_read_flash_mtp_config",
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
        elif name == "memcpy":
            assert z <= 0x100
            uc.mem_write(x, bytes(uc.mem_read(y, z)))
            result = x
        elif name == "syna_tcm_set_up_flash_access":
            assert x == TCM and y
            self.calls.append(("setup", z & 0xffffffff, w & 0xffffffff))
            result = self.case["setup"]
            if result >= 0:
                put(uc, TCM+9, "<B", 11)
                for off, fmt, val in ((0x20, "<Q", TCM+0xe0),
                                      (0x28, "<I", 8), (0x2c, "<I", self.case["block"]),
                                      (0x30, "<I", 12), (0x3c, "<I", 16)):
                    put(uc, y+off, fmt, val)
                put(uc, TCM+0xe0, "<I", 0xa5b6c700 | self.case["version"])
                if self.case.get("no_boot"):
                    put(uc, y+0x20, "<Q", 0)
        elif name in ("syna_tcm_read_flash_boot_cs_config", "syna_tcm_read_flash_mtp_config"):
            assert x == TCM
            boot, = struct.unpack("<Q", uc.mem_read(y+0x20, 8))
            block, = struct.unpack("<I", uc.mem_read(y+0x2c, 4))
            assert boot == TCM+0xe0 and block == self.case["block"]
            self.calls.append(("read", name, block, w & 0xffffffff, v & 0xffffffff, u & 0xffffffff))
            result = self.case["read"]
            if result >= 0 and self.case["source"]:
                length = self.case["source_length"]
                put(uc, z, "<QII", OLD, length, length)
        elif name == "syna_tcm_switch_fw_mode":
            assert x == TCM
            self.calls.append(("switch", y & 255, z & 0xffffffff))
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
        uc.mem_write(OLD, bytes(range(256)))
        uc.mem_write(NEW, bytes([0xcc])*0x100)
        args = (TCM if case["device"] else 0, NEW if case["dest"] else 0,
                case["length"], 0x1234, case["delay"])
        for i, val in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, val)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=20000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Config read did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(NEW, 0x100)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    counts = {}
    for kind in ("cs", "mtp"):
        symbol = "syna_tcm_read_"+kind+"_data"
        stock, candidate = (ConfigReader(path, symbol) for path in (a.stock, a.candidate))
        count = 0
        for setup, read, block, version, length, source, managed, delay in itertools.product(
                (-5, 0), (-5, 0), (0, 4, 16), (0, 2, 3), (1, 16, 32),
                (0, 1, 2), (False, True), (0, 1)):
            case = dict(setup=setup, read=read, block=block, version=version, length=length,
                        source=source != 0, source_length=length if source == 2 else length-1,
                        managed=managed, delay=delay, mode=1, device=True, dest=True)
            old, new = stock.run_case(case), candidate.run_case(case)
            assert old == new, (kind, case, old[:2], new[:2])
            count += 1
        base = dict(setup=0, read=0, block=4, version=3, length=1, source=True,
                    source_length=1, managed=True, delay=1, mode=11, device=True, dest=True)
        for change in (dict(device=False), dict(dest=False), dict(length=0), dict(mode=11)):
            case = dict(base, **change)
            assert stock.run_case(case) == candidate.run_case(case)
            count += 1
        if kind == "mtp":
            result, calls, _ = candidate.run_case(dict(base, no_boot=True))
            assert result == 0xffffffea and not any(c[0] == "read" for c in calls)
        counts[kind] = count
    total = sum(counts.values())
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=total, passed=total, match=True, readers=counts,
                          missing_boot_info_guard_cases=1,
                          device_access=False,
                          scope="Mocked CS and MTP reads, descriptor fields, errors and mode changes. No physical flash access."),
                     indent=2))


if __name__ == "__main__":
    main()
