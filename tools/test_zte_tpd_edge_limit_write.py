#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare edge-limit setting writes with modeled parsing and user copies."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_gestures import Touch, TEXT, DEVICE, STACK, STUB, STOP, arm

USER = 0xb00000
KEYS = (b"algo_open", b"jitter_pixel", b"jitter_timer", b"click_pixel",
        b"long_press_open", b"long_press_timer", b"long_press_pixel")


def keyword_table(path):
    """Resolve the table's string relocations and verify its IDs."""
    with path.open("rb") as f:
        elf = ELFFile(f)
        symbols = elf.get_section_by_name(".symtab")
        table, = symbols.get_symbol_by_name("ztp_algo_info_l")
        assert table["st_size"] == 16 * len(KEYS)
        data = elf.get_section(table["st_shndx"]).data()
        entries = {}
        for section in elf.iter_sections():
            if section["sh_type"] != "SHT_RELA" or section["sh_info"] != table["st_shndx"]:
                continue
            for rel in section.iter_relocations():
                offset = rel["r_offset"] - table["st_value"]
                if not 0 <= offset < table["st_size"]:
                    continue
                assert offset % 16 == 8 and rel["r_info_type"] == 257
                sym = symbols.get_symbol(rel["r_info_sym"])
                pos = sym["st_value"] + rel["r_addend"]
                key = elf.get_section(sym["st_shndx"]).data()[pos:].split(b"\0", 1)[0]
                start = table["st_value"] + offset - 8
                ident = int.from_bytes(data[start:start+4], "little")
                entries[ident] = key
        assert tuple(entries[i] for i in range(len(KEYS))) == KEYS


class EdgeWrite(Touch):
    functions = ("tp_edge_report_limit_write",)
    services = dict.fromkeys(("_printk", "__check_object_size", "_inline_copy_from_user",
                              "get_tp_algo_item_id", "kstrtouint", "kstrtouint_from_user",
                              "strchr", "strsep", "__stack_chk_fail", "__arch_copy_from_user",
                              "_copy_from_user", "copy_from_user", "__fortify_panic", "memset"), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(USER, 0x1000)
        with path.open("rb") as f:
            elf = ELFFile(f)
            symbols = elf.get_section_by_name(".symtab")
            targets = {}
            for name in ("_inline_copy_from_user", "get_tp_algo_item_id"):
                for sym in symbols.get_symbol_by_name(name) or []:
                    if isinstance(sym["st_shndx"], int):
                        stub = STUB + (0xb00 if name == "_inline_copy_from_user" else 0xc00)
                        self.stubs[stub] = name
                        self.uc.mem_write(stub, struct.pack("<I", 0xd65f03c0))
                        targets[TEXT + sym["st_value"]] = stub
            start, size = self.fn["tp_edge_report_limit_write"]
            for pc in range(start, start+size, 4):
                word, = struct.unpack("<I", self.uc.mem_read(pc, 4))
                if word & 0xfc000000 != 0x94000000:
                    continue
                delta = word & 0x03ffffff
                if delta & 0x02000000:
                    delta -= 0x04000000
                target = pc + 4*delta
                if target in targets:
                    stub = targets[target]
                    self.uc.mem_write(pc, struct.pack("<I", 0x94000000 | (((stub-pc) >> 2) & 0x03ffffff)))

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0+i)

    def cstring(self, addr, limit=256):
        data = bytearray()
        for i in range(limit):
            ch = self.uc.mem_read(addr+i, 1)[0]
            if not ch:
                return bytes(data)
            data.append(ch)
        raise AssertionError("Unterminated string")

    @staticmethod
    def number(text):
        text = text.removesuffix(b"\n")
        if text.startswith(b"+"):
            text = text[1:]
        if not text or not all(48 <= c <= 57 for c in text):
            return None
        value = int(text)
        return value if value <= 0xffffffff else None

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        x, y, z, w = (self.x(i) for i in range(4))
        result = 0
        if name in ("_inline_copy_from_user", "__arch_copy_from_user", "_copy_from_user", "copy_from_user"):
            assert y == USER and z == min(len(self.data), 100)
            if self.fail:
                result = z or 1
            elif z:
                uc.mem_write(x, bytes(uc.mem_read(y, z)))
        elif name == "memset":
            uc.mem_write(x, bytes([y & 255]) * z)
            result = x
        elif name == "get_tp_algo_item_id":
            text = self.cstring(x)
            result = next((i for i, key in enumerate(KEYS) if key in text), -5)
        elif name in ("kstrtouint", "kstrtouint_from_user"):
            if name == "kstrtouint":
                assert y == 10
                value, dest = self.number(self.cstring(x)), z
            else:
                assert x == USER and y == min(len(self.data), 100) and z == 10
                value, dest = self.number(self.data[:y]), w
            if value is None:
                result = -22
            else:
                uc.mem_write(dest, struct.pack("<I", value))
        elif name == "strchr":
            data = self.cstring(x)
            pos = data.find(bytes([y & 255]))
            result = x+pos if pos >= 0 else 0
        elif name == "strsep":
            pointer, = struct.unpack("<Q", uc.mem_read(x, 8))
            assert self.cstring(y) == b","
            if pointer:
                data = self.cstring(pointer)
                pos = data.find(b",")
                if pos >= 0:
                    uc.mem_write(pointer+pos, b"\0")
                uc.mem_write(x, struct.pack("<Q", pointer+pos+1 if pos >= 0 else 0))
                result = pointer
        elif name in ("__stack_chk_fail", "__fortify_panic"):
            raise AssertionError("Stack check failed")
        elif name not in ("_printk", "__check_object_size"):
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, data, width, fail):
        uc = self.uc
        self.data, self.fail = data, fail
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE+0x442, struct.pack("<H", width))
        uc.mem_write(USER, data+b"\0")
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK+0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, USER),
                         (arm.UC_ARM64_REG_X2, len(data)), (arm.UC_ARM64_REG_X3, 0),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn["tp_edge_report_limit_write"][0], STOP, count=30000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0), bytes(uc.mem_read(DEVICE, 0x2000))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    for path in (a.stock, a.candidate):
        keyword_table(path)
    old, new = (EdgeWrite(path) for path in (a.stock, a.candidate))
    inputs = [b"0", b"1\n", b"5", b"6", b"10", b"11", b"x"]
    inputs += [key+b":"+v for key in KEYS[:-1] for v in (b"0", b"1", b"255", b"x")]
    inputs += [b"long_press_pixel:"+v for v in (b"1,2,3,4", b"1,x,3", b"0", b"x", b"255,0")]
    cases = 0
    differences = []
    for case in itertools.product(inputs, (0, 1080, 1440, 65535), (False, True)):
        x, y = old.run(*case), new.run(*case)
        if x != y:
            differences.append(dict(input_hex=case[0].hex(), width=case[1], copy_failure=case[2],
                                    stock_return=x[0], candidate_return=y[0],
                                    stock_fields=x[1][20:65].hex(), candidate_fields=y[1][20:65].hex()))
        cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=cases, passed=cases-len(differences), match=not differences,
                          differences=len(differences), examples=differences[:6], device_access=False,
                          keyword_table_verified=True,
                          scope="Edge-limit writes with modeled parsing, keyword lookup and user copy."), indent=2))
    if differences and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
