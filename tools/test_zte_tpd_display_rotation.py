#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the three display-rotation commands and their failure paths."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from unicorn import UC_HOOK_MEM_READ_UNMAPPED, UC_ERR_READ_UNMAPPED, UcError

from test_zte_tpd_play_game import PlayGame
from test_zte_tpd_static_config import put, string_at, TCM
from test_zte_tpd_buffer_copy import arm, STACK, STOP


class Rotation(PlayGame):
    def __init__(self, path, symbol):
        super().__init__(path, symbol)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        self.uc.hook_add(UC_HOOK_MEM_READ_UNMAPPED, self.fault)

    def fault(self, uc, access, address, size, value, ctx):
        self.fault_address = address
        return False

    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        if name == "_printk":
            args = [uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3)]
            fmt = string_at(uc, args[0])
            self.calls.append((name, fmt, string_at(uc, args[1]),
                               args[2] & 0xffffffff if "%d" in fmt else None))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif name == "syna_tcm_set_dynamic_config":
            args = [uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(4)]
            self.calls.append((name, args[0], args[1] & 255, args[2] & 65535, args[3] & 0xffffffff))
            result = self.results[self.command_index]
            self.command_index += 1
            uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
        else:
            super().service(uc, pc, size, ctx)

    def run_rotation(self, present, device, value, rotation, delay, results):
        uc = self.uc
        self.calls, self.results, self.command_index, self.fault_address = [], results, 0, None
        put(uc, TCM, "<Q", device)
        put(uc, TCM + 0x60c, "<I", rotation)
        for reg, val in ((arm.UC_ARM64_REG_X0, TCM if present else 0),
                         (arm.UC_ARM64_REG_X1, value & 0xffffffff),
                         (arm.UC_ARM64_REG_X2, delay), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK + 0xfff0)):
            uc.reg_write(reg, val)
        try:
            uc.emu_start(self.start, STOP, count=10000)
        except UcError as exc:
            if not present and exc.errno == UC_ERR_READ_UNMAPPED and self.fault_address == 0x60c:
                return ("stock_pointer_fault", self.fault_address, self.calls.copy())
            raise
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Rotation did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = [Rotation(path, "syna_dev_set_display_rotation") for path in (a.stock, a.candidate)]
    count, failed, examples = 0, 0, []
    for case in itertools.product((False, True), (0, TCM + 0x1000), (-1, 0, 1, 90, 270),
            (0, 1, 3, 0xffff, 0xffffffff), (0, 37),
            ((-5, 0, 0), (0, -5, 0), (0, 0, -5), (0, 0, 0), (7, 7, 7))):
        x, y = old.run_rotation(*case), new.run_rotation(*case)
        count += 1
        if x != y:
            failed += 1
            if len(examples) < 5:
                examples.append({"case": case, "stock": x, "candidate": y})
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          examples=examples, device_access=False,
                          scope="Mocked command sequence, failures, logging and null-pointer fault"), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
