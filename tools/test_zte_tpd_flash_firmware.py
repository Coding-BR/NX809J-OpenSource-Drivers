#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare firmware update sequencing with all hardware services mocked."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_flash_caller import FlashCaller, TCM, BUF, OLD, DEVICE
from test_zte_tpd_buffer_copy import STACK, STOP, arm
from test_zte_tpd_static_config import put


class FirmwareCaller(FlashCaller):
    extra_stubs = ("syna_tcm_set_up_flash_access", "syna_tcm_update_flash_block",
                   "syna_tcm_reset", "__mutex_init", "__stack_chk_fail",
                   "__fortify_panic")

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
            total = int.from_bytes(uc.mem_read(y+0x8c, 4), "little")
            flag = int.from_bytes(uc.mem_read(TCM+0x388, 4), "little")
            self.calls.append(("setup", z & 0xffffffff, w & 0xffffffff, total, flag))
            result = self.case["setup"]
            if result >= 0:
                put(uc, y+0x88, "<B", self.case["feature"])
                put(uc, y+0x40, "<Q", BUF if self.case["buffer"] else 0)
                put(uc, TCM+9, "<B", self.case["after"])
        elif name == "syna_tcm_update_flash_block":
            assert x == TCM and y and z in (OLD+0x30, OLD+0x70)
            part = "firmware" if z == OLD+0x30 else "config"
            self.calls.append(("update", part, w & 0xffffffff, v & 0xffffffff, u & 0xffffffff))
            result = self.case[part]
        elif name == "syna_tcm_reset":
            assert x == TCM
            self.calls.append(("reset", y & 0xffffffff))
            result = self.case["reset"]
        elif name == "syna_request_managed_device":
            self.calls.append(("managed", self.case["managed"]))
            result = DEVICE if self.case["managed"] else 0
        elif name == "devm_kfree":
            assert x == DEVICE
            self.calls.append(("free", y))
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls = case, []
        uc.mem_write(TCM, bytes(0x400))
        uc.mem_write(OLD, bytes(0x100))
        put(uc, TCM+9, "<B", case["mode"])
        put(uc, TCM+0xb2, "<H", case["status"])
        put(uc, TCM+0x20c, "<I", 100)
        put(uc, OLD, "<I", int(case["image_size"]))
        put(uc, OLD+0x40, "<I", 123)
        put(uc, OLD+0x80, "<I", 45)
        args = (TCM if case["device"] else 0, OLD if case["image"] else 0,
                case["flags"], 23, 42, case["delay"], case["option"])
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
    stock, candidate = (FirmwareCaller(path, "syna_tcm_do_fw_update_ex")
                        for path in (a.stock, a.candidate))
    count = 0
    for mode, status, flags, feature, option, delay, errors in itertools.product(
            (1, 2, 11), (0, 1), (0, 1, 8, 9), (0, 1), (0, 1), (0, 1),
            ((0, 0, 0, 0), (-5, 0, 0, 0), (0, -5, 0, 0),
             (0, 0, -5, 0), (0, 0, 0, -5))):
        setup, firmware, config, reset = errors
        case = dict(mode=mode, status=status, flags=flags, feature=feature, option=option,
                    delay=delay, setup=setup, firmware=firmware, config=config, reset=reset,
                    after=11, buffer=True, managed=True, device=True, image=True, image_size=True)
        old, new = stock.run_case(case), candidate.run_case(case)
        assert old == new, (case, old, new)
        count += 1
    base = dict(mode=11, status=1, flags=9, feature=1, option=1, delay=1,
                setup=0, firmware=0, config=0, reset=0, after=2, buffer=False,
                managed=True, device=True, image=True, image_size=True)
    for change in (dict(device=False), dict(image=False), dict(image_size=False),
                   dict(managed=False), dict(after=2), dict(option=0)):
        case = dict(base, **change)
        assert stock.run_case(case) == candidate.run_case(case), case
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Mocked setup, partition update and reset sequencing. The underlying flash-block implementation is not validated by this test."),
                     indent=2))


if __name__ == "__main__":
    main()
