#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare MTP erase command construction. All writes are emulated."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_flash_caller import FlashCaller, TCM, OLD, DEVICE
from test_zte_tpd_buffer_copy import STACK, STUB, STOP, arm
from test_zte_tpd_static_config import put

CALLBACK = STUB+0x900


class EraseCaller(FlashCaller):
    extra_stubs = ("syna_tcm_set_up_flash_access", "syna_tcm_switch_fw_mode",
                   "__mutex_init", "__stack_chk_fail")

    def __init__(self, path):
        super().__init__(path, "syna_tcm_erase_mtp_data")
        self.stubs[CALLBACK] = "write_message"
        self.uc.mem_write(CALLBACK-4, struct.pack("<II", 0x24203a8e, 0xd65f03c0))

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
                put(uc, TCM+9, "<B", self.case["after"])
                put(uc, y+0x20, "<Q", TCM+0xe0 if not self.case.get("no_boot") else 0)
                put(uc, y+0x28, "<I", self.case["erase"])
                put(uc, y+0x3c, "<I", self.case["page"])
                put(uc, TCM+0xe0, "<B", self.case["version"])
                put(uc, TCM+0xf5, "<B", self.case["count"])
        elif name == "write_message":
            assert x == TCM and y == 17 and v == 0 and w in (2, 4)
            self.calls.append(("write", bytes(uc.mem_read(z, w)).hex(), u & 0xffffffff))
            result = self.case["write"]
        elif name == "syna_tcm_switch_fw_mode":
            assert x == TCM
            self.calls.append(("switch", y & 255, z & 0xffffffff))
        elif name == "syna_request_managed_device":
            self.calls.append(("managed", self.case["managed"]))
            result = DEVICE if self.case["managed"] else 0
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case, present=True):
        uc = self.uc
        self.case, self.calls = case, []
        uc.mem_write(TCM, bytes(0x400))
        uc.mem_write(OLD, bytes(0x100))
        put(uc, TCM+9, "<B", case["mode"])
        put(uc, TCM+0x48, "<Q", OLD)
        put(uc, OLD+0x14, "<B", case["flags"])
        put(uc, TCM+0x1e8, "<I", case["delay"])
        put(uc, TCM+0x20c, "<I", case["timeout"])
        put(uc, TCM+0x398, "<Q", CALLBACK)
        uc.reg_write(arm.UC_ARM64_REG_X0, TCM if present else 0)
        uc.reg_write(arm.UC_ARM64_REG_X1, case["delay_mode"])
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=20000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Erase command did not return")
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (EraseCaller(path) for path in (a.stock, a.candidate))
    count = 0
    for page, erase, n, version, mode, after, delay_mode, flags, write in itertools.product(
            (0, 1, 255, 256, 65535, 0xffffffff), (1, 256, 131070), (0, 1, 255),
            (2, 3), (1, 11), (2, 11), (0, 1), (0, 1), (-5, 0)):
        case = dict(page=page, erase=erase, count=n, version=version, mode=mode, after=after,
                    delay_mode=delay_mode, flags=flags, write=write, setup=0,
                    delay=17, timeout=100, managed=True)
        old, new = stock.run_case(case), candidate.run_case(case)
        assert old == new, (case, old, new)
        count += 1
    base = dict(page=256, erase=1, count=1, version=3, mode=1, after=11,
                delay_mode=1, flags=0, write=0, setup=0, delay=17, timeout=100, managed=True)
    for change in (dict(setup=-5), dict(managed=False), dict(timeout=0, delay_mode=0)):
        case = dict(base, **change)
        assert stock.run_case(case) == candidate.run_case(case)
        count += 1
    result, calls = candidate.run_case(dict(base, no_boot=True))
    assert result == 0xffffffea and not any(c[0] == "write" for c in calls)
    result, calls = candidate.run_case(dict(base, erase=0))
    assert result == 0xffffffea and not any(c[0] == "write" for c in calls)
    result, calls = candidate.run_case(base, present=False)
    assert result == 0xffffff0f and not calls
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, invalid_input_safety_cases=3,
                          device_access=False,
                          scope="Emulated command payloads, timing and error paths. No hardware erase was performed."),
                     indent=2))


if __name__ == "__main__":
    main()
