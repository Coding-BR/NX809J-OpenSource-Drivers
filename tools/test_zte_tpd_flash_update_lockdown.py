#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare lockdown update control flow using a simulated flash transport."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_flash_caller import FlashCaller, TCM, BUF, OLD, NEW, DEVICE
from test_zte_tpd_buffer_copy import STACK, STOP, arm
from test_zte_tpd_static_config import put


class LockdownCaller(FlashCaller):
    extra_stubs = ("syna_tcm_set_up_flash_access", "syna_tcm_switch_fw_mode",
                   "syna_tcm_read_flash_boot_config", "syna_tcm_check_flash_block",
                   "syna_tcm_write_flash", "syna_tcm_get_partition_id_string",
                   "__mutex_init", "__stack_chk_fail", "__fortify_panic")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w, v, u = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6))
        result = 0
        if name in ("_printk", "__mutex_init", "syna_tcm_get_partition_id_string"):
            pass
        elif name in ("__stack_chk_fail", "__fortify_panic"):
            raise ValueError(name)
        elif name == "syna_tcm_set_up_flash_access":
            assert x == TCM and y
            flag = int.from_bytes(uc.mem_read(TCM+0x388, 4), "little")
            self.calls.append(("setup", z & 0xffffffff, w & 0xffffffff, flag))
            result = self.case["setup"]
            if result >= 0:
                put(uc, y+0x40, "<Q", BUF if self.case["access_buf"] else 0)
                put(uc, TCM+9, "<B", self.case["after"])
        elif name == "syna_tcm_read_flash_boot_config":
            assert x == TCM and y and z
            self.calls.append(("read", w & 0xffffffff))
            result = self.case["read"]
            if result >= 0:
                put(uc, y+0x38, "<I", self.case["start"])
                put(uc, z, "<Q", NEW)
                put(uc, z+8, "<I", 16)
                put(uc, z+12, "<I", self.case["config_len"])
                uc.mem_write(NEW, bytes(16))
                uc.mem_write(NEW+self.case["config_len"]-7,
                             bytes([0x80 if self.case["locked"] else 0]))
        elif name == "syna_tcm_check_flash_block":
            assert x == TCM and y and z == OLD+0x270
            self.calls.append(("check",))
            result = self.case["check"]
        elif name == "syna_tcm_write_flash":
            assert x == TCM and y and v == 8 and OLD+0x500 <= w <= OLD+0x5f8
            self.calls.append(("write", z & 0xffffffff, v, u & 0xffffffff,
                               bytes(uc.mem_read(w, 8))))
            result = self.case["write"]
        elif name == "syna_tcm_switch_fw_mode":
            assert x == TCM
            self.calls.append(("switch", y & 255, z & 0xffffffff))
        elif name == "syna_request_managed_device":
            available = self.case["managed"][min(self.index, len(self.case["managed"])-1)]
            self.index += 1
            self.calls.append(("managed", available))
            result = DEVICE if available else 0
        elif name == "devm_kfree":
            assert x == DEVICE
            self.calls.append(("free", y))
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls, self.index = case, [], 0
        uc.mem_write(TCM, bytes(0x400))
        uc.mem_write(OLD, bytes(0x600))
        uc.mem_write(OLD+0x500, bytes(range(256)))
        put(uc, TCM+9, "<B", case["mode"])
        put(uc, TCM+0x20c, "<I", 100)
        put(uc, TCM+0x1e8, "<I", 17)
        put(uc, OLD, "<I", int(case["image_size"]))
        put(uc, OLD+0x270, "<B", case["valid"])
        put(uc, OLD+0x278, "<Q", OLD+0x500 if case["data"] else 0)
        put(uc, OLD+0x280, "<I", case["size"])
        put(uc, OLD+0x288, "<B", 10)
        args = (TCM if case["device"] else 0, OLD if case["image"] else 0, case["delay"])
        for i, v in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, v)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=20000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                int.from_bytes(uc.mem_read(TCM+0x388, 4), "little"))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (LockdownCaller(path, "syna_tcm_update_lockdown_config")
                        for path in (a.stock, a.candidate))
    count = 0
    for setup, read, check, write, locked, delay, mode, size, access_buf in itertools.product(
            (0, -5), (0, -5), (-5, 0, 1), (0, -5), (False, True),
            (0, 1), (1, 11), (8, 16), (False, True)):
        case = dict(setup=setup, read=read, check=check, write=write, locked=locked,
                    delay=delay, mode=mode, size=size, access_buf=access_buf,
                    after=11, start=256, config_len=16, managed=(True,),
                    device=True, image=True, image_size=True, valid=1, data=True)
        old, new = stock.run_case(case), candidate.run_case(case)
        assert old == new, (case, old, new)
        count += 1
    base = dict(setup=0, read=0, check=1, write=0, locked=False, delay=1, mode=11,
                size=8, access_buf=True, after=11, start=256, config_len=16,
                managed=(True,), device=True, image=True, image_size=True, valid=1, data=True)
    for change in (dict(device=False), dict(image=False), dict(image_size=False),
                   dict(valid=0), dict(data=False), dict(size=7), dict(managed=(False,))):
        case = dict(base, **change)
        assert stock.run_case(case) == candidate.run_case(case), case
        count += 1
    for change in (dict(config_len=7), dict(size=16, start=0xffffffff)):
        result, calls, flag = candidate.run_case(dict(base, **change))
        assert result == 0xffffffea and not flag and not any(c[0] == "write" for c in calls)
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          safety_cases=2,
                          scope="Mocked lockdown reads and writes only. Candidate guards short reads and address overflow."),
                     indent=2))


if __name__ == "__main__":
    main()
