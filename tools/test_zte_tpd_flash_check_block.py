#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare partition eligibility logic with the original ARM64 function."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_flash_caller import FlashCaller, TCM, BUF, OLD
from test_zte_tpd_buffer_copy import STACK, STOP, arm
from test_zte_tpd_static_config import put


class CheckBlock(FlashCaller):
    extra_stubs = ()

    def service(self, uc, pc, size, ctx):
        if self.stubs[pc] != "_printk":
            raise ValueError(self.stubs[pc])
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def run_case(self, case):
        uc = self.uc
        uc.mem_write(TCM, bytes(0x400))
        uc.mem_write(BUF, bytes(0x90))
        uc.mem_write(OLD, bytes(0x40))
        put(uc, TCM+0xb8, "<H", case["app_start"])
        put(uc, TCM+0xba, "<H", case["app_size"])
        put(uc, BUF+0x20, "<Q", TCM+0xe0 if case["boot"] else 0)
        put(uc, BUF+0x2c, "<I", case["block"])
        put(uc, TCM+0xe0, "<B", case["version"])
        put(uc, TCM+0xec, "<H", case["boot1"])
        put(uc, TCM+0xf0, "<H", case["boot3"])
        put(uc, OLD+0x10, "<I", case["size"])
        put(uc, OLD+0x14, "<I", case["start"])
        put(uc, OLD+0x18, "<B", case["id"])
        for i, val in enumerate((TCM if case["device"] else 0,
                                 BUF if case["access"] else 0,
                                 OLD if case["part"] else 0)):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, val)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=20000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    old, new = (CheckBlock(path, "syna_tcm_check_flash_block") for path in (a.stock, a.candidate))
    count = 0
    base = dict(app_start=2, app_size=16, boot=True, block=4, version=3,
                boot1=2, boot3=3, size=16, start=8, id=1, device=True, access=True, part=True)
    for ident, size, start, block, version, app_start, app_size in itertools.product(
            (0, 1, 2, 3, 5, 7, 9, 17, 19, 21, 255), (0, 1, 7, 8, 16, 32),
            (0, 8, 12, 24), (0, 4, 8), (1, 2, 3, 4), (0, 2), (0, 16)):
        case = dict(base, id=ident, size=size, start=start, block=block, version=version,
                    app_start=app_start, app_size=app_size)
        x, y = old.run_case(case), new.run_case(case)
        assert x == y, (case, hex(x), hex(y))
        count += 1
    for change in (dict(access=False), dict(part=False)):
        case = dict(base, **change)
        assert old.run_case(case) == new.run_case(case)
        count += 1
    for change in (dict(id=19, boot=False), dict(id=3, device=False)):
        assert new.run_case(dict(base, **change)) == 0xffffffea
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          safety_cases=2, scope="Partition eligibility only. Missing boot info and device are guarded."),
                     indent=2))


if __name__ == "__main__":
    main()
