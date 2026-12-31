#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare CS and MTP data readers with mocked flash configuration."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_flash_caller import FlashCaller, TCM, OLD, DEVICE
from test_zte_tpd_buffer_copy import MEM, STACK, STOP, arm
from test_zte_tpd_static_config import put

SOURCE = MEM+0x9000


class DataReader(FlashCaller):
    extra_stubs = FlashCaller.extra_stubs + (
        "syna_tcm_read_flash_boot_cs_config", "syna_tcm_read_flash_mtp_config")

    def __init__(self, path, kind):
        super().__init__(path, "syna_tcm_read_"+kind+"_data")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w, v, u = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6))
        result = 0
        if name in ("_printk", "__mutex_init"):
            pass
        elif name == "__stack_chk_fail":
            raise ValueError(name)
        elif name == "memcpy":
            assert z <= 256
            if z:
                uc.mem_write(x, bytes(uc.mem_read(y, z)))
            result = x
        elif name == "syna_tcm_set_up_flash_access":
            assert x == TCM and y
            self.calls.append(("setup", z & 0xffffffff, w & 0xffffffff))
            result = self.case["setup"]
            if result >= 0:
                put(uc, y+0x20, "<Q", 0 if self.case.get("no_boot") else TCM+0xe0)
                put(uc, y+0x2c, "<I", self.case["block"])
                put(uc, TCM+9, "<B", self.case["after"])
        elif name == "syna_tcm_switch_fw_mode":
            assert x == TCM
            self.calls.append(("switch", y & 255, z & 0xffffffff))
        elif name in ("syna_tcm_read_flash_boot_cs_config", "syna_tcm_read_flash_mtp_config"):
            assert x == TCM and y and z
            self.calls.append(("delegate", name, w & 0xffffffff, v & 0xffffffff, u & 0xffffffff))
            result = self.case["delegate"]
            if self.case["source"]:
                put(uc, z, "<QII", SOURCE, self.case["capacity"], self.case["capacity"])
        elif name == "syna_request_managed_device":
            available = self.case["managed"][min(self.index, len(self.case["managed"])-1)]
            self.index += 1
            self.calls.append(("managed", available))
            result = DEVICE if available else 0
        elif name == "devm_kfree":
            self.calls.append(("free", x, y))
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls, self.index = case, [], 0
        uc.mem_write(TCM, bytes(0x400))
        put(uc, TCM+9, "<B", case["mode"])
        put(uc, TCM+0xe0, "<B", case["version"])
        put(uc, TCM+0x1e8, "<I", 100)
        put(uc, TCM+0x20c, "<I", 200)
        uc.mem_write(OLD, bytes([0xcc])*256)
        uc.mem_write(SOURCE, bytes(range(256)))
        args = (TCM if case["device"] else 0, OLD if case["dest"] else 0,
                case["length"], 0x15, case["delay"])
        for i, val in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, val)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=30000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(OLD, 256)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    counts = {}
    base = dict(mode=2, after=11, version=3, block=4, length=7, delay=1, setup=0,
                delegate=0, source=True, capacity=16, managed=(True,), device=True, dest=True)
    for kind in ("cs", "mtp"):
        old, new = (DataReader(path, kind) for path in (a.stock, a.candidate))
        count = 0
        for version, block, length, delay, setup, delegate, source, capacity in itertools.product(
                (1, 3), (0, 4, 16), (1, 7, 32), (0, 1), (-5, 0), (-5, 0),
                (False, True), (0, 8, 32)):
            case = dict(base, version=version, block=block, length=length, delay=delay,
                        setup=setup, delegate=delegate, source=source, capacity=capacity)
            x, y = old.run_case(case), new.run_case(case)
            assert x == y, (kind, case, x[:2], y[:2])
            count += 1
        for change in (dict(device=False), dict(dest=False), dict(length=0),
                       dict(mode=11, setup=-5), dict(after=2),
                       dict(managed=(False,))):
            case = dict(base, **change)
            assert old.run_case(case) == new.run_case(case)
            count += 1
        if kind == "mtp":
            result, *_ = new.run_case(dict(base, no_boot=True))
            assert result == 0xffffffea
        counts[kind] = count
    total = sum(counts.values())
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=total, passed=total, match=True, readers=counts,
                          missing_boot_guard_cases=1, device_access=False,
                          scope="Mocked CS and MTP data reads, alignment, mode changes and errors. No physical access."),
                     indent=2))


if __name__ == "__main__":
    main()
