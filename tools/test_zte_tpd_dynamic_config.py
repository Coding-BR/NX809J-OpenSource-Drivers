#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare dynamic configuration commands with mocked ARM64 transport."""
import argparse
import hashlib
import itertools
import json
import struct
from unicorn import UC_HOOK_CODE
from pathlib import Path

from test_zte_tpd_static_config import StaticConfig, put, TCM, TRANSPORT, OUTPUT, DATA, CALLBACK
from test_zte_tpd_buffer_copy import arm, STACK, STOP


class DynamicConfig(StaticConfig):
    extra_stubs = StaticConfig.extra_stubs + ("__stack_chk_fail",)
    def __init__(self, path, symbol):
        super().__init__(path, symbol)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for pc in range(self.start, self.start + 0x180, 4):
            word, = struct.unpack("<I", self.uc.mem_read(pc, 4))
            if word & 0xffe0001f == 0xd4200000 and word != 0xd4304500:
                self.uc.hook_add(UC_HOOK_CODE, self.trap, begin=pc, end=pc)

    def service(self, uc, pc, size, ctx):
        if self.stubs.get(pc) == "__stack_chk_fail":
            raise ValueError("Stack canary failure")
        if pc == CALLBACK:
            args = tuple(uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(6))
            self.calls.append(("write_message", args[0], args[1] & 255,
                               bytes(uc.mem_read(args[2], args[3])),
                               args[3], args[4], args[5] & 0xffffffff))
            uc.reg_write(arm.UC_ARM64_REG_X0, self.result & 0xffffffffffffffff)
        else:
            super().service(uc, pc, size, ctx)

    def run_dynamic(self, operation, present, mode, delay, flags, config_id,
                    value, length, result, valid_cfi):
        uc = self.uc
        self.calls, self.result, self.trapped = [], result, False
        put(uc, CALLBACK - 4, "<I", 0x24203a8e if valid_cfi else 0)
        uc.mem_write(TCM, bytes(0x2400))
        uc.mem_write(TRANSPORT, bytes(0x40))
        uc.mem_write(OUTPUT, bytes([0xa5]) * 64)
        uc.mem_write(DATA, bytes(range(64)))
        put(uc, TCM + 9, "<B", mode)
        put(uc, TCM + 0x48, "<Q", TRANSPORT)
        put(uc, TRANSPORT + 0x14, "<B", flags)
        put(uc, TCM + 0x20c, "<I", 37)
        put(uc, TCM + 0x398, "<Q", CALLBACK)
        put(uc, TCM + 0x148, "<QII", DATA, 64, length)
        x2 = OUTPUT if operation == "get" else value
        for reg, val in ((arm.UC_ARM64_REG_X0, TCM if present else 0),
                         (arm.UC_ARM64_REG_X1, config_id), (arm.UC_ARM64_REG_X2, x2),
                         (arm.UC_ARM64_REG_X3, delay), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK + 0xfff0)):
            uc.reg_write(reg, val)
        try:
            uc.emu_start(self.start, STOP, count=10000)
        except Exception as exc:
            raise RuntimeError((operation, present, mode, delay, flags, config_id, value, length, result, valid_cfi,
                                hex(uc.reg_read(arm.UC_ARM64_REG_PC)), self.calls)) from exc
        if self.trapped:
            return ("cfi_trap", self.calls.copy())
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Dynamic configuration did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(OUTPUT, 64)).hex())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    count, failed, examples = 0, 0, []
    for operation in ("get", "set"):
        symbol = "syna_tcm_" + operation + "_dynamic_config"
        old, new = DynamicConfig(a.stock, symbol), DynamicConfig(a.candidate, symbol)
        cases = itertools.chain(
            [(operation, False, 1, 0, 0, 0, 0, 0, 0, True),
             (operation, True, 1, 0, 0, 0, 0, 2, 0, False)],
            ((operation, True, *case, True) for case in itertools.product(
                (0, 1, 2), (0, 7), (0, 1, 2), (0, 0x7f, 255),
                (0, 0x1234, 0xffff), (0, 1, 2, 5), (-5, 0, 7))))
        for case in cases:
            x, y = old.run_dynamic(*case), new.run_dynamic(*case)
            count += 1
            if x != y:
                failed += 1
                if len(examples) < 5:
                    examples.append({"case": case, "stock": x, "candidate": y})
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          examples=examples, device_access=False,
                          scope="Mocked dynamic commands, response, CFI and logging"), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
