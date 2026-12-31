#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare CS update search and write construction using simulated flash."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_flash_caller import FlashCaller, TCM, BUF, OLD, NEW, DEVICE
from test_zte_tpd_buffer_copy import STACK, STOP, arm
from test_zte_tpd_static_config import put


class CsCaller(FlashCaller):
    extra_stubs = ("syna_tcm_set_up_flash_access", "syna_tcm_switch_fw_mode",
                   "syna_tcm_read_flash_boot_config", "syna_tcm_write_flash",
                   "__mutex_init", "__stack_chk_fail", "__fortify_panic")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w, v, u = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6))
        result = 0
        if name in ("_printk", "__mutex_init"):
            pass
        elif name in ("__stack_chk_fail", "__fortify_panic"):
            raise ValueError(name)
        elif name == "syna_tcm_set_up_flash_access":
            assert x == TCM and y
            flag = int.from_bytes(uc.mem_read(TCM+0x388, 4), "little")
            self.calls.append(("setup", z & 0xffffffff, w & 0xffffffff, flag))
            result = self.case["setup"]
            if result >= 0:
                put(uc, y+0x2c, "<I", self.case["block"])
                put(uc, y+0x40, "<Q", BUF if self.case["access_buf"] else 0)
                put(uc, TCM+9, "<B", self.case["after"])
        elif name == "syna_tcm_read_flash_boot_config":
            assert x == TCM and y and z
            self.calls.append(("read", w & 0xffffffff))
            result = self.case["read"]
            if result >= 0:
                put(uc, y+0x38, "<I", self.case["start"])
                put(uc, z, "<Q", NEW)
                put(uc, z+8, "<I", self.case["capacity"])
                put(uc, z+12, "<I", self.case["length_read"])
        elif name == "syna_tcm_write_flash":
            assert x == TCM and y and NEW <= w < NEW+512 and 0 < v <= 64
            self.calls.append(("write", z & 0xffffffff, v, u & 0xffffffff,
                               bytes(uc.mem_read(w, v))))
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
        elif name in ("memcpy", "memset"):
            assert z <= 512
            if z:
                uc.mem_write(x, bytes(uc.mem_read(y, z)) if name == "memcpy"
                             else bytes([y & 255])*z)
            result = x
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls, self.index = case, [], 0
        uc.mem_write(TCM, bytes(0x400))
        put(uc, TCM+9, "<B", case["mode"])
        put(uc, TCM+0x20c, "<I", 100)
        put(uc, TCM+0x1e8, "<I", 17)
        uc.mem_write(OLD, bytes(range(64)))
        buf = bytearray([0x55]*512)
        n = case["length_read"]
        if n >= 136:
            buf[case["free"]:case["free"]+32] = bytes(32)
            buf[n-7] = 0x80
        uc.mem_write(NEW, bytes(buf))
        args = (TCM if case["device"] else 0, OLD if case["data"] else 0,
                case["length"], case["offset"], case["delay"])
        for i, v in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, v)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=20000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                int.from_bytes(uc.mem_read(TCM+0x388, 4), "little"),
                bytes(uc.mem_read(NEW, 512)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (CsCaller(path, "syna_tcm_update_cs_config")
                        for path in (a.stock, a.candidate))
    count = 0
    for block, offset, length, free, read_len, delay, errors in itertools.product(
            (4, 8), (0, 1, 16, 24), (1, 4, 9), (0, 32), (160, 256),
            (0, 1), ((0, 0, 0), (-5, 0, 0), (0, -5, 0), (0, 0, -5))):
        setup, read, write = errors
        case = dict(block=block, offset=offset, length=length, free=free,
                    length_read=read_len, capacity=512, delay=delay, setup=setup,
                    read=read, write=write, mode=11, after=11, access_buf=True,
                    managed=(True,), device=True, data=True, start=256)
        old, new = stock.run_case(case), candidate.run_case(case)
        assert old == new, (case, old[:3], new[:3])
        count += 1
    base = dict(block=4, offset=0, length=4, free=32, length_read=160,
                capacity=512, delay=1, setup=0, read=0, write=0, mode=11,
                after=11, access_buf=True, managed=(True,), device=True, data=True, start=256)
    for change in (dict(device=False), dict(data=False), dict(length=0),
                   dict(managed=(False,)), dict(after=2)):
        case = dict(base, **change)
        assert stock.run_case(case) == candidate.run_case(case), case
        count += 1
    for change, error in ((dict(block=0), -22), (dict(length_read=100), -22),
                          (dict(capacity=100), -22), (dict(offset=200), -28),
                          (dict(start=0xffffffff, free=32, offset=4), -22)):
        result, calls, flag, _ = candidate.run_case(dict(base, **change))
        assert result == error & 0xffffffff and not flag and not any(c[0] == "write" for c in calls)
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          safety_cases=5,
                          scope="Mocked CS slot search and write construction. Candidate rejects short buffers, overflow and insufficient space."),
                     indent=2))


if __name__ == "__main__":
    main()
