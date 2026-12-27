#!/usr/bin/env python3
"""Check ARM64 dispatch of all ten delayed edge-release callbacks in isolation."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_PROT_READ
from unicorn.arm64_const import UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X30, UC_ARM64_REG_SP, UC_ARM64_REG_PC

TEXT, BSS, STACK = 0x100000, 0x200000, 0x300000
STRIDE = 0x88
SLOTS = 10


def dispatch(path):
    rows = []
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian or elf["e_type"] != "ET_REL":
            raise ValueError("Expected a little-endian ARM64 relocatable module")
        syms = elf.get_section_by_name(".symtab")

        def symbol(name):
            objects = syms.get_symbol_by_name(name) or []
            if len(objects) != 1 or not isinstance(objects[0]["st_shndx"], int):
                raise ValueError(f"Expected one definition of {name}")
            return objects[0]

        contacts = symbol("point_report_info")
        bss = elf.get_section(contacts["st_shndx"])
        if bss["sh_type"] != "SHT_NOBITS" or contacts["st_size"] != STRIDE * SLOTS:
            raise ValueError("Unexpected location or length of point_report_info")
        edge = symbol("edge_long_press_up")
        code_idx = edge["st_shndx"]
        section = elf.get_section(code_idx).data()
        target = TEXT + edge["st_value"]
        relocations = [r for s in elf.iter_sections() if s["sh_type"] == "SHT_RELA"
                       and s["sh_info"] == code_idx and s["sh_link"] == elf.get_section_index(".symtab")
                       for r in s.iter_relocations()]
        for slot in range(SLOTS):
            name = f"tpd_id{slot}_report_work"
            fn = symbol(name)
            if fn["st_shndx"] != code_idx:
                raise ValueError("Workers and edge callback must be in the same code section")
            start = fn["st_value"]
            code = bytearray(section[start:start + fn["st_size"]])
            for rel in relocations:
                off = rel["r_offset"] - start
                if not 0 <= off < len(code):
                    continue
                sym = syms.get_symbol(rel["r_info_sym"])
                kind = rel["r_info_type"]
                addr = sym["st_value"] + rel["r_addend"]
                word, = struct.unpack_from("<I", code, off)
                if kind == 283 and sym["st_shndx"] == code_idx and TEXT + addr == target:
                    word = (word & ~0x3ffffff) | (((addr - (start + off)) >> 2) & 0x3ffffff)
                elif sym["st_shndx"] == contacts["st_shndx"] and kind in (275, 277, 286):
                    addr += BSS
                    if kind == 275:
                        page = (addr >> 12) - ((TEXT + start + off) >> 12)
                        word = (word & ~0x60ffffe0) | ((page & 3) << 29) | (((page >> 2) & 0x7ffff) << 5)
                    else:
                        shift = 3 if kind == 286 else 0
                        if addr % (1 << shift):
                            raise ValueError("Unaligned data reference")
                        word = (word & ~0x003ffc00) | (((addr & 4095) >> shift) << 10)
                else:
                    raise ValueError(f"Unexpected {kind} relocation to {sym.name} in {name}")
                struct.pack_into("<I", code, off, word)
            uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
            uc.mem_map(TEXT, (len(section) + 4095) & ~4095)
            uc.mem_write(TEXT + start, bytes(code))
            uc.mem_map(BSS, (bss["sh_size"] + 4095) & ~4095, UC_PROT_READ)
            uc.mem_map(STACK, 0x2000)
            uc.reg_write(UC_ARM64_REG_SP, STACK + 0x1ff0)
            uc.reg_write(UC_ARM64_REG_X30, TEXT + start + len(code))
            uc.reg_write(UC_ARM64_REG_X0, 0x410000)
            uc.reg_write(UC_ARM64_REG_X1, 0x420000)
            pointers = [0x100000000 + i * 0x40 for i in range(SLOTS)]
            for i, value in enumerate(pointers):
                addr = BSS + contacts["st_value"] + i * STRIDE + 0x80
                uc.mem_write(addr, struct.pack("<Q", value))
            uc.emu_start(TEXT + start, target, count=64)
            ptr = uc.reg_read(UC_ARM64_REG_X0)
            arg = uc.reg_read(UC_ARM64_REG_X1) & 0xffff
            rows.append({
                "worker": name, "reached_edge_release": uc.reg_read(UC_ARM64_REG_PC) == target,
                "input_from_requested_slot": ptr == pointers[slot], "reported_id": arg,
            })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    cases = []
    for slot, (old, new) in enumerate(zip(dispatch(args.stock), dispatch(args.candidate))):
        ok = old == new and old["reached_edge_release"] and old["input_from_requested_slot"] and old["reported_id"] == slot
        cases.append({"slot": slot, "stock": old, "candidate": new, "match": ok})
    passed = sum(case["match"] for case in cases)
    print(json.dumps({
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "case_count": len(cases), "passed": passed, "match": passed == SLOTS,
        "device_access": False, "cases": cases,
    }, indent=2))
    if passed != SLOTS:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
