#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare display-rotation sysfs writes with modeled user copies."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_setting_writes import Writes, USER, CALLBACK, CALLBACK_TYPE
from test_zte_tpd_gestures import TEXT, DEVICE, STACK, STUB, STOP, arm


class Display(Writes):
    functions = ("set_display_rotation",)
    services = dict.fromkeys(("_printk", "__check_object_size", "kstrtouint",
                              "_inline_copy_from_user", "__stack_chk_fail", "__arch_copy_from_user",
                              "_copy_from_user", "copy_from_user", "memset", "__fortify_panic"), 0)

    def __init__(self, path):
        super().__init__(path)
        with path.open("rb") as f:
            elf = ELFFile(f)
            table = elf.get_section_by_name(".symtab")
            sym, = table.get_symbol_by_name("_inline_copy_from_user")
            target = TEXT + sym["st_value"]
        start, length = self.fn["set_display_rotation"]
        for pc in range(start, start + length, 4):
            word, = struct.unpack("<I", self.uc.mem_read(pc, 4))
            if word & 0xfc000000 != 0x94000000:
                continue
            delta = word & 0x03ffffff
            if delta & 0x02000000:
                delta -= 0x04000000
            if pc + delta * 4 == target:
                stub = STUB + 0x900
                self.stubs[stub] = "_inline_copy_from_user"
                self.uc.mem_write(stub, struct.pack("<I", 0xd65f03c0))
                self.uc.mem_write(pc, struct.pack("<I", 0x94000000 | (((stub-pc) >> 2) & 0x03ffffff)))

    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        if name == "__check_object_size":
            assert self.x(1) <= 9
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif name in ("_inline_copy_from_user", "__arch_copy_from_user", "_copy_from_user", "copy_from_user"):
            dest, src, count = (self.x(i) for i in range(3))
            assert src == USER and count <= 9
            if self.fail_copy and count:
                uc.reg_write(arm.UC_ARM64_REG_X0, count or 1)
            else:
                uc.mem_write(dest, bytes(uc.mem_read(src, count))) if count else None
                uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif name == "memset":
            dst, value, count = (self.x(i) for i in range(3))
            if count:
                uc.mem_write(dst, bytes([value & 255]) * count)
            uc.reg_write(arm.UC_ARM64_REG_X0, dst)
        elif name == "__fortify_panic":
            raise AssertionError("Fortify check failed")
        elif name == "kstrtouint":
            src, base, out = (self.x(i) for i in range(3))
            assert base == 0
            text = bytes(uc.mem_read(src, 10)).split(b"\0", 1)[0].removesuffix(b"\n")
            valid = bool(text) and all(48 <= byte <= 57 for byte in text)
            value = int(text) if valid else 1 << 32
            if value <= 0xffffffff:
                uc.mem_write(out, struct.pack("<I", value))
                result = 0
            else:
                result = -22
            uc.reg_write(arm.UC_ARM64_REG_X0, result & ((1 << 64) - 1))
        else:
            super().service(uc, pc, size, ctx)

    def run_display(self, data, callback, fail_copy):
        uc = self.uc
        self.events, self.fail_command, self.fail_copy = [], False, fail_copy
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + 0xe90, struct.pack("<Q", CALLBACK if callback else 0))
        uc.mem_write(USER, data or b"\0")
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, value in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, USER),
                           (arm.UC_ARM64_REG_X2, len(data)), (arm.UC_ARM64_REG_X3, 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn["set_display_rotation"][0], STOP, count=4000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0), tuple(self.events), bytes(uc.mem_read(DEVICE, 0x2000))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (Display(path) for path in (a.stock, a.candidate))
    cases = 0
    for data, callback, fail_copy in itertools.product(
            (b"", b"0", b"1\n", b"3", b"90", b"255", b"x", b"-1", b"1234567890"),
            (False, True), (False, True)):
        x, y = old.run_display(data, callback, fail_copy), new.run_display(data, callback, fail_copy)
        if x != y:
            raise AssertionError(((data, callback, fail_copy), x[:2], y[:2]))
        cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "case_count": cases, "passed": cases, "match": True, "device_access": False,
                      "scope": "Display rotation write with modeled user copies, parsing and callback."}, indent=2))


if __name__ == "__main__":
    main()
