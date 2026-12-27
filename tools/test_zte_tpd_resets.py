#!/usr/bin/env python3
"""Run the two ARM64 zte_tpd point resets offline against a byte-level oracle."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_MEM_WRITE
from unicorn.arm64_const import UC_ARM64_REG_PC, UC_ARM64_REG_X30

SLOTS, STRIDE = 10, 0x88
LENGTH = SLOTS * STRIDE
FUNCTIONS = ("ghost_check_reset", "tpd_clean_all_event")
CODE, DATA, STOP = 0x100000, 0x200000, 0x300000
GUARD = 0x1000
PATTERNS = {
    "ones": b"\xff" * LENGTH,
    "ascending": bytes(1 + i % 255 for i in range(LENGTH)),
    "per_slot": bytes(0x30 + i // STRIDE for i in range(LENGTH)),
    "cleared": bytes(LENGTH),
}


def extract(path):
    """Relocate just the two leaf functions and their shared BSS in isolation."""
    with path.open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian or elf["e_type"] != "ET_REL":
            raise ValueError("Expected a little-endian ARM64 relocatable module")
        symbols = elf.get_section_by_name(".symtab")

        def unique(name):
            matches = symbols.get_symbol_by_name(name) or []
            if len(matches) != 1 or not isinstance(matches[0]["st_shndx"], int):
                raise ValueError(f"Expected one definition of {name}")
            return matches[0]

        points = unique("point_report_info")
        bss_index = points["st_shndx"]
        bss = elf.get_section(bss_index)
        if (bss["sh_type"] != "SHT_NOBITS" or points["st_size"] != LENGTH
                or points["st_value"] + LENGTH > bss["sh_size"]):
            raise ValueError("Unexpected point_report_info layout")
        result = {}
        for name in FUNCTIONS:
            fn = unique(name)
            index = fn["st_shndx"]
            begin = fn["st_value"]
            code = bytearray(elf.get_section(index).data()[begin:begin + fn["st_size"]])
            for section in elf.iter_sections():
                if section["sh_type"] != "SHT_RELA" or section["sh_info"] != index:
                    continue
                table = elf.get_section(section["sh_link"])
                for rel in section.iter_relocations():
                    off = rel["r_offset"] - begin
                    if not 0 <= off < len(code):
                        continue
                    sym = table.get_symbol(rel["r_info_sym"])
                    if sym["st_shndx"] != bss_index:
                        raise ValueError(f"Unexpected target {sym.name} in {name}")
                    target = DATA + GUARD + sym["st_value"] + rel["r_addend"]
                    word, = struct.unpack_from("<I", code, off)
                    kind = rel["r_info_type"]
                    if kind == 275:  # R_AARCH64_ADR_PREL_PG_HI21
                        page = (target >> 12) - ((CODE + off) >> 12)
                        word = (word & ~0x60ffffe0) | ((page & 3) << 29) | (((page >> 2) & 0x7ffff) << 5)
                    elif kind in (277, 278, 284, 285, 286):  # ADD or LD/ST low 12 bits
                        shift = {277: 0, 278: 0, 284: 1, 285: 2, 286: 3}[kind]
                        if target % (1 << shift):
                            raise ValueError("Unaligned low address")
                        word = (word & ~0x003ffc00) | (((target & 4095) >> shift) << 10)
                    else:
                        raise ValueError(f"Unsupported relocation {kind} in {name}")
                    struct.pack_into("<I", code, off, word)
            result[name] = (bytes(code), GUARD + points["st_value"], 2 * GUARD + bss["sh_size"])
        return result


def exercise(image, initial, allowed):
    code, start, span = image
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    uc.mem_map(CODE, (len(code) + 4095) & ~4095)
    uc.mem_write(CODE, code)
    uc.mem_map(DATA, (span + 4095) & ~4095)
    before = b"\xa5" * start + initial + b"\x5a" * (span - start - LENGTH)
    uc.mem_write(DATA, before)
    written = set()

    def record_write(_machine, _access, address, size, _value, _user):
        offset = address - DATA - start
        written.update(range(offset, offset + size))

    uc.hook_add(UC_HOOK_MEM_WRITE, record_write)
    uc.reg_write(UC_ARM64_REG_X30, STOP)
    uc.emu_start(CODE, STOP, count=2048)
    if uc.reg_read(UC_ARM64_REG_PC) != STOP:
        raise ValueError("Reset did not return within the instruction limit")
    after = bytes(uc.mem_read(DATA, span))
    actual = after[start:start + LENGTH]
    expected = bytes(0 if i in allowed else b for i, b in enumerate(initial))
    guards = before[:start] == after[:start] and before[start + LENGTH:] == after[start + LENGTH:]
    return {
        "points_sha256": hashlib.sha256(actual).hexdigest(),
        "layout_matches": actual == expected,
        "other_fields_preserved": all(actual[i] == b for i, b in enumerate(initial) if i not in allowed),
        "guards_preserved": guards,
        "unexpected_bytes_written": len(written - allowed),
        "ok": actual == expected and guards and not (written - allowed),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = extract(args.stock), extract(args.candidate)
    cases = []
    for name in FUNCTIONS:
        offsets = set(range(0x5c, 0x60))
        if name == "tpd_clean_all_event":
            offsets.update(range(0x50, 0x5b))
        allowed = {slot * STRIDE + off for slot in range(SLOTS) for off in offsets}
        for pattern, initial in PATTERNS.items():
            old, new = (exercise(obj[name], initial, allowed) for obj in (stock, candidate))
            cases.append({
                "function": name, "pattern": pattern, "expected_reset_bytes": len(allowed),
                "stock": old, "candidate": new, "match": old == new and old["ok"] and new["ok"],
            })
    passed = sum(case["match"] for case in cases)
    print(json.dumps({
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "case_count": len(cases), "passed": passed, "match": passed == len(cases),
        "slot_count": SLOTS, "stride": STRIDE, "device_access": False, "cases": cases,
    }, indent=2))
    if passed != len(cases):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
