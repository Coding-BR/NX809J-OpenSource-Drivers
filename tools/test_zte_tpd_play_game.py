#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare game-mode setting with a mocked dynamic configuration command."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_static_config import StaticConfig, put, TCM
from test_zte_tpd_buffer_copy import arm, STACK, STOP


class PlayGame(StaticConfig):
    extra_stubs = ("syna_tcm_set_dynamic_config", "__stack_chk_fail")

    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        if name == "__stack_chk_fail":
            raise ValueError("Stack canary failure")
        if name == "syna_tcm_set_dynamic_config":
            args = tuple(uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(4))
            self.calls.append((name, args[0], args[1] & 255, args[2] & 65535, args[3] & 0xffffffff))
            uc.reg_write(arm.UC_ARM64_REG_X0, self.result & 0xffffffffffffffff)
        else:
            super().service(uc, pc, size, ctx)

    def run_play(self, present, device, value, delay, result):
        uc = self.uc
        self.calls, self.result, self.trapped = [], result, False
        put(uc, TCM, "<Q", device)
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, TCM if present else 0),
                         (arm.UC_ARM64_REG_X1, value & 0xffffffff),
                         (arm.UC_ARM64_REG_X2, delay), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK + 0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Game mode routine did not return")
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = [PlayGame(path, "syna_dev_set_play_game") for path in (a.stock, a.candidate)]
    count, failed, examples = 0, 0, []
    for case in itertools.product((False, True), (0, TCM + 0x1000),
            (-2147483648, -257, -1, 0, 1, 2, 3, 4, 255, 256, 65535, 2147483647),
            (0, 7, 0xffffffff), (-5, 0, 7)):
        x, y = old.run_play(*case), new.run_play(*case)
        count += 1
        if x != y:
            failed += 1
            if len(examples) < 5:
                examples.append({"case": case, "stock": x, "candidate": y})
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          examples=examples, device_access=False,
                          scope="Mocked dynamic command, input and logging"), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
