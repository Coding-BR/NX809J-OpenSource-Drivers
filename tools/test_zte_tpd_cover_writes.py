#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare fold, glove and smart-cover writes and callback type checks."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE, UC_HOOK_INTR
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP, arm

USER, CALLBACK = 0xb00000, 0xb01800
TYPE_ID = 0x6af8b499
SLOTS = {"tp_smart_cover_write": 0xe40, "tp_glove_write": 0xe50,
         "tp_fold_state_write": 0xfc0}


class CoverWrites(Touch):
    functions = tuple(SLOTS)
    services = dict.fromkeys(("_printk", "kstrtouint_from_user", "__stack_chk_fail"), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(USER, 0x2000)
        self.uc.hook_add(UC_HOOK_CODE, self.callback, begin=CALLBACK, end=CALLBACK)
        self.uc.hook_add(UC_HOOK_INTR, self.interrupt)

    def x(self, n):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + n)

    def callback(self, uc, pc, size, context):
        assert self.x(0) == DEVICE
        self.events.append(self.x(1) & 0xffffffff)
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def interrupt(self, uc, number, context):
        pc = uc.reg_read(arm.UC_ARM64_REG_PC)
        instruction, = struct.unpack("<I", uc.mem_read(pc, 4))
        assert number == 7 and instruction & 0xffe0001f == 0xd4200000
        immediate = (instruction >> 5) & 0xffff
        assert immediate == 0x8228
        self.trap = (immediate, uc.reg_read(arm.UC_ARM64_REG_X8) == CALLBACK,
                     uc.reg_read(arm.UC_ARM64_REG_X17) & 0xffffffff)
        uc.emu_stop()

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        result = 0
        if name == "kstrtouint_from_user":
            src, count, base, dest = (self.x(i) for i in range(4))
            assert src == USER and count == len(self.data) and base == 10
            text = self.data.removesuffix(b"\n")
            valid = bool(text) and all(48 <= byte <= 57 for byte in text)
            value = int(text) if valid else 1 << 32
            if value > 0xffffffff:
                result = -22
            else:
                uc.mem_write(dest, struct.pack("<I", value))
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & ((1 << 64) - 1))

    def run(self, name, data, present, valid):
        uc = self.uc
        self.data, self.events, self.trap = data, [], None
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + SLOTS[name], struct.pack("<Q", CALLBACK if present else 0))
        uc.mem_write(USER, data or b"\0")
        uc.mem_write(CALLBACK - 4, struct.pack("<II", TYPE_ID if valid else TYPE_ID ^ 1, 0xd65f03c0))
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, value in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, USER),
                           (arm.UC_ARM64_REG_X2, len(data)), (arm.UC_ARM64_REG_X3, 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[name][0], STOP, count=5000)
        assert self.trap or uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (None if self.trap else self.x(0), tuple(self.events), self.trap)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--report-only", action="store_true")
    args = parser.parse_args()
    old, new = (CoverWrites(path) for path in (args.stock, args.candidate))
    cases = traps = calls = 0
    differences = []
    for case in itertools.product(SLOTS, (b"0", b"1\n", b"2", b"4294967295", b"-1", b"x", b""),
                                  (False, True), (False, True)):
        left, right = old.run(*case), new.run(*case)
        if left != right:
            differences.append(dict(writer=case[0], input_hex=case[1].hex(),
                                    callback_present=case[2], valid_type=case[3],
                                    stock=left, candidate=right))
        calls += bool(left[1])
        traps += bool(left[2])
        cases += 1
    assert calls and traps
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=cases, passed=cases - len(differences), match=not differences,
                          differences=len(differences), examples=differences[:6], callback_cases=calls,
                          cfi_trap_cases=traps, device_access=False,
                          scope="Three proc writers with modeled user parsing and callback type checks."), indent=2))
    if differences and not args.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
