#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the stock and extracted machine index helper using ARM64 emulation."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

STOCK_SHA = "644b4356c03c055d9875d14ed42de3b3ebfb2daf693ac1e31ccee0b77ecdc64b"
CODE, SERVICES, INPUT, STACK, STOP, RODATA = (0x1000000, 0x1100000, 0x1200000,
                                             0x1300000, 0x1400000, 0x2000000)
SERVICE = {"strlen": SERVICES, "strnstr": SERVICES + 16,
           "_printk": SERVICES + 32, "wcd_usbss_switch_update": SERVICES + 48}


def load_function(path, name):
    """Relocate only the instruction types and read-only sections used here."""
    sections = {}
    with path.open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL":
            raise ValueError("Expected relocatable AArch64 ELF")
        symbols = elf.get_section_by_name(".symtab")
        matches = symbols.get_symbol_by_name(name)
        if not matches or len(matches) != 1:
            raise ValueError("Missing or ambiguous function " + name)
        sym = matches[0]
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        code = bytearray(elf.get_section(idx).data()[start:start + size])
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != idx:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                pos = rel["r_offset"] - start
                if not 0 <= pos < size:
                    continue
                typ = rel["r_info_type"]
                target = table.get_symbol(rel["r_info_sym"])
                addend = rel["r_addend"]
                if typ in (282, 283):
                    if target.name not in SERVICE:
                        raise ValueError("Unexpected call " + target.name)
                    dest = SERVICE[target.name] + addend
                    delta = (dest - (CODE + pos)) // 4
                    word = (0x14000000 if typ == 282 else 0x94000000) | (delta & 0x3ffffff)
                elif typ in (275, 277, 278, 285):
                    secidx = target["st_shndx"]
                    if not isinstance(secidx, int):
                        raise ValueError("Unexpected data symbol " + target.name)
                    sec = elf.get_section(secidx)
                    if not sec.name.startswith((".rodata", ".data")):
                        raise ValueError("Unexpected data section " + sec.name)
                    if secidx not in sections:
                        base = RODATA + len(sections) * 0x100000
                        sections[secidx] = (base, sec.data(), sec.name)
                    dest = sections[secidx][0] + target["st_value"] + addend
                    word, = struct.unpack_from("<I", code, pos)
                    if typ == 275:
                        pages = ((dest & ~0xfff) - ((CODE + pos) & ~0xfff)) >> 12
                        imm = pages & 0x1fffff
                        word = (word & ~((3 << 29) | (0x7ffff << 5))) | ((imm & 3) << 29) | ((imm >> 2) << 5)
                    else:
                        shift = {277: 0, 278: 0, 285: 2}[typ]
                        if dest & ((1 << shift) - 1):
                            raise ValueError("Unaligned data relocation")
                        word = (word & ~(0xfff << 10)) | (((dest & 0xfff) >> shift) << 10)
                else:
                    raise ValueError(f"Unexpected relocation {typ} at {pos:#x}")
                struct.pack_into("<I", code, pos, word)
    return bytes(code), list(sections.values())


class Runner:
    def __init__(self, image):
        code, sections = image
        self.uc = uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        uc.mem_map(CODE, (len(code) + 4095) & ~4095)
        uc.mem_write(CODE, code)
        self.sections = sections
        for base, data, _ in sections:
            uc.mem_map(base, max(4096, (len(data) + 4095) & ~4095))
            uc.mem_write(base, data)
        for addr in (SERVICES, INPUT, STACK, STOP):
            uc.mem_map(addr, 0x1000)
        for addr in SERVICE.values():
            uc.mem_write(addr, struct.pack("<I", 0xd65f03c0))
        uc.hook_add(UC_HOOK_CODE, self.service, begin=SERVICES, end=SERVICES + 63)

    def cstring(self, ptr):
        return bytes(self.uc.mem_read(ptr, 256)).split(b"\0", 1)[0]

    def service(self, uc, pc, size, unused):
        x0 = uc.reg_read(arm.UC_ARM64_REG_X0)
        if pc == SERVICES:
            value = len(self.cstring(x0))
        elif pc == SERVICES + 16:
            needle = self.cstring(uc.reg_read(arm.UC_ARM64_REG_X1))
            limit = uc.reg_read(arm.UC_ARM64_REG_X2)
            at = self.cstring(x0)[:limit].find(needle)
            value = x0 + at if at >= 0 else 0
        else:
            raise AssertionError("Unexpected service")
        uc.reg_write(arm.UC_ARM64_REG_X0, value)

    def run(self, value):
        data = value.encode("ascii") + b"\0"
        if len(data) > 256:
            raise ValueError("Input too long")
        uc = self.uc
        uc.mem_write(INPUT, data)
        uc.reg_write(arm.UC_ARM64_REG_X0, INPUT)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0xff0)
        uc.emu_start(CODE, STOP, count=3000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise AssertionError("Function did not return")
        result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
        return result - (1 << 32) if result & (1 << 31) else result


def expected(s):
    if not any(t in s for t in ("TDM", "MI2S", "AUXPCM")):
        return -22
    for token, index in (("LPAIF_RXTX", 3), ("LPAIF_WSA", 5), ("LPAIF_VA", 4)):
        if token in s:
            return index
    if "LPAIF_AUD" in s:
        return 6 if "PRIMARY" in s else 2 if "SECONDARY" in s else -22
    if "LPAIF" in s:
        return 0 if "PRIMARY" in s else 1 if "SECONDARY" in s else -22
    return -22


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    p.add_argument("--candidate-module", action="store_true", help="Test the full diagnostic module")
    args = p.parse_args()
    if hashlib.sha256(args.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    stock = Runner(load_function(args.stock, "get_mi2s_tdm_auxpcm_intf_index"))
    candidate_name = "get_mi2s_tdm_auxpcm_intf_index" if args.candidate_module else "nx809j_test_machine_index"
    candidate = Runner(load_function(args.candidate, candidate_name))
    tokens = ("TDM", "MI2S", "AUXPCM", "LPAIF_RXTX", "LPAIF_WSA", "LPAIF_VA",
              "LPAIF_AUD", "LPAIF", "PRIMARY", "SECONDARY", "other")
    cases = {"", "tdm lpaif primary", "LPAIF_PRIMARY_TDM", "LPAIF_AUD_SECONDARY_MI2S"}
    for length in range(1, 4):
        for parts in itertools.product(tokens, repeat=length):
            cases.add("-".join(parts))
            cases.add("xx" + "_".join(parts) + "xx")
    digest = hashlib.sha256()
    for name in sorted(cases):
        old, new, want = stock.run(name), candidate.run(name), expected(name)
        if old != new or new != want:
            raise AssertionError(f"{name!r}: stock={old} candidate={new} expected={want}")
        digest.update(name.encode() + b"\0")
    report = {
        "stock_sha256": STOCK_SHA,
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "candidate_kind": "module" if args.candidate_module else "fixture",
        "compared_cases": len(cases), "inputs_sha256": digest.hexdigest(),
        "scope": "Only the interface-name index helper. Kernel strlen and strnstr are simulated. No module or device test.",
    }
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
