#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare headset writes with modeled user copy, parsing and callbacks."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_cover_writes import CoverWrites, USER, CALLBACK, TYPE_ID
from test_zte_tpd_gestures import DEVICE, STACK, STOP, TEXT, STUB, arm


class HeadsetWrites(CoverWrites):
    functions = ("headset_state_store",)
    services = dict.fromkeys(("_printk", "__stack_chk_fail", "__check_object_size",
                              "_inline_copy_from_user", "kstrtouint", "memset",
                              "__arch_copy_from_user", "__fortify_panic"), 0)

    def __init__(self, path):
        super().__init__(path)
        # Stock uses a direct local branch for the user-copy helper.
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            table = elf.get_section_by_name(".symtab")
            helpers = [s for s in table.get_symbol_by_name("_inline_copy_from_user") or []
                       if isinstance(s["st_shndx"], int)]
            if helpers:
                target, stub = TEXT + helpers[0]["st_value"], STUB + 0xc00
                self.stubs[stub] = "_inline_copy_from_user"
                self.uc.mem_write(stub, struct.pack("<I", 0xd65f03c0))
                start, length = self.fn["headset_state_store"]
                for pc in range(start, start + length, 4):
                    word, = struct.unpack("<I", self.uc.mem_read(pc, 4))
                    if word & 0xfc000000 != 0x94000000:
                        continue
                    delta = word & 0x03ffffff
                    if delta & 0x02000000:
                        delta -= 0x04000000
                    if pc + 4 * delta == target:
                        self.uc.mem_write(pc, struct.pack("<I", 0x94000000 | (((stub-pc) >> 2) & 0x03ffffff)))

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        x, y, z = (self.x(i) for i in range(3))
        result = 0
        if name == "memset":
            if z > 0x1000:
                raise AssertionError("Unexpected clear size")
            uc.mem_write(x, bytes((y & 255,)) * z)
            result = x
        elif name in ("_inline_copy_from_user", "__arch_copy_from_user"):
            assert y == USER and z == min(len(self.data), 9)
            if self.fail_copy:
                result = z
            else:
                uc.mem_write(x, bytes(uc.mem_read(y, z)))
        elif name == "kstrtouint":
            assert y == 0
            data = bytearray()
            for i in range(10):
                byte = uc.mem_read(x + i, 1)[0]
                if not byte:
                    break
                data.append(byte)
            text = bytes(data).removesuffix(b"\n")
            try:
                if not text or text.startswith(b"-"):
                    raise ValueError()
                base = 16 if text.lower().lstrip(b"+").startswith(b"0x") else 8 if text.lstrip(b"+").startswith(b"0") else 10
                value = int(text, base)
                if not 0 <= value <= 0xffffffff:
                    raise ValueError()
                uc.mem_write(z, struct.pack("<I", value))
            except ValueError:
                result = -22
        elif name in ("__stack_chk_fail", "__fortify_panic"):
            raise AssertionError("Stack check failed")
        elif name not in ("_printk", "__check_object_size"):
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & ((1 << 64) - 1))

    def run(self, data, present, valid, fail_copy):
        uc = self.uc
        self.data, self.fail_copy, self.events, self.trap = data, fail_copy, [], None
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + 0xe70, struct.pack("<Q", CALLBACK if present else 0))
        uc.mem_write(USER, data or b"\0")
        uc.mem_write(CALLBACK - 4, struct.pack("<II", TYPE_ID if valid else TYPE_ID ^ 1, 0xd65f03c0))
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, USER),
                         (arm.UC_ARM64_REG_X2, len(data)), (arm.UC_ARM64_REG_X3, 0),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn["headset_state_store"][0], STOP, count=5000)
        assert self.trap or uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (None if self.trap else self.x(0), tuple(self.events), self.trap)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    stock, candidate = (HeadsetWrites(path) for path in (a.stock, a.candidate))
    count = calls = traps = 0
    differences = []
    for case in itertools.product((b"0", b"1\n", b"2", b"0x10", b"077", b"-1", b"x", b"", b"1234567890"),
                                  (False, True), (False, True), (False, True)):
        x, y = stock.run(*case), candidate.run(*case)
        if x != y:
            differences.append(dict(input_hex=case[0].hex(), present=case[1], valid_type=case[2],
                                    copy_failure=case[3], stock=x, candidate=y))
        count += 1
        calls += bool(x[1])
        traps += bool(x[2])
    assert calls and traps
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(differences), match=not differences,
                          differences=len(differences), examples=differences[:6],
                          callback_cases=calls, cfi_trap_cases=traps, device_access=False,
                          scope="Headset write with modeled user copy, parsing and callbacks."), indent=2))
    if differences and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
