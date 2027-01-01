#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare capped proc commands, numeric parsing and typed callbacks."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE
from elftools.elf.elffile import ELFFile
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STUB, STOP, arm
from test_zte_tpd_setting_writes import USER

CALLBACK = STUB + 0x800
SLOTS = {"tp_pen_only_write": (0xf88, 0xe1d63dc1),
         "headset_state_store": (0xe70, 0x6af8b499)}


class NumberWrites(Touch):
    functions = tuple(SLOTS)
    services = dict.fromkeys(("_printk", "__check_object_size", "kstrtouint", "__stack_chk_fail",
                              "__arch_copy_from_user", "_copy_from_user", "copy_from_user", "memset", "__fortify_panic"), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(USER, 4096)
        self.uc.mem_write(CALLBACK, struct.pack("<I", 0xd65f03c0))
        self.uc.hook_add(UC_HOOK_CODE, self.callback, begin=CALLBACK, end=CALLBACK)
        # Stock calls its local user-copy helper directly.
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            symbols = elf.get_section_by_name(".symtab").get_symbol_by_name("_inline_copy_from_user") or []
            for symbol in symbols:
                if isinstance(symbol["st_shndx"], int):
                    address = 0x100000 + symbol["st_value"]
                    self.uc.mem_write(address, struct.pack("<I", 0xd65f03c0))
                    self.uc.hook_add(UC_HOOK_CODE, self.copy_helper, begin=address, end=address)

    def copy_helper(self, uc, pc, size, ctx):
        dst, src, n = (self.x(i) for i in range(3))
        if n:
            uc.mem_write(dst, bytes(uc.mem_read(src, n)))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def x(self, n):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + n)

    def callback(self, uc, pc, size, ctx):
        assert self.x(0) == DEVICE
        self.events.append(self.x(1) & (255 if self.name == "tp_pen_only_write" else 0xffffffff))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def service(self, uc, pc, size, ctx):
        if pc == CALLBACK:
            return
        name = self.stubs[pc]
        result = 0
        if name == "memset":
            dst, value, n = (self.x(i) for i in range(3))
            if n:
                uc.mem_write(dst, bytes([value & 255]) * n)
            result = dst
        elif name in ("__arch_copy_from_user", "_copy_from_user", "copy_from_user"):
            dst, src, n = (self.x(i) for i in range(3))
            if n:
                uc.mem_write(dst, bytes(uc.mem_read(src, n)))
        elif name == "kstrtouint":
            src, base, out = (self.x(i) for i in range(3))
            assert base == 0
            raw = bytes(uc.mem_read(src, 10)).split(b"\0", 1)[0].removesuffix(b"\n")
            try:
                text = raw.decode("ascii")
                radix = 16 if text.lower().startswith("0x") else 8 if text.startswith("0") else 10
                value = int(text, radix)
                if value < 0 or value > 0xffffffff:
                    raise ValueError
                uc.mem_write(out, struct.pack("<I", value))
            except (ValueError, UnicodeError):
                result = -22
        elif name in ("__stack_chk_fail", "__fortify_panic"):
            raise AssertionError("Stack check failed")
        elif name not in ("_printk", "__check_object_size"):
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & ((1 << 64) - 1))

    def run(self, name, data, callback, initial):
        uc = self.uc
        self.name, self.events = name, []
        slot, tag = SLOTS[name]
        uc.mem_write(CALLBACK - 4, struct.pack("<I", tag))
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + 1089, bytes([initial]))
        uc.mem_write(DEVICE + slot, struct.pack("<Q", CALLBACK if callback else 0))
        uc.mem_write(USER, data or b"\0")
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, USER),
                         (arm.UC_ARM64_REG_X2, len(data)), (arm.UC_ARM64_REG_X3, 0),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn[name][0], STOP, count=4000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0), tuple(self.events), bytes(uc.mem_read(DEVICE, 0x2000))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (NumberWrites(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product(SLOTS, (b"0\n", b"1", b"0x10\n", b"012\n", b"256\n",
                                          b"1234567890", b"x", b""), (False, True), (0, 7)):
        x, y = old.run(*case), new.run(*case)
        if x != y:
            raise AssertionError((case, x[:2], y[:2], x[2] == y[2]))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Pen and headset commands with modeled capped parsing and callbacks."), indent=2))


if __name__ == "__main__":
    main()
