#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the SYNX enable callback, accounting for printk source line numbers."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection

NAME = "synx_fence_enable_handler"


def read_function(path):
    with open(path, "rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        symbols = elf.get_section_by_name(".symtab")
        function = next(s for s in symbols.iter_symbols() if s.name == NAME)
        index, start, size = function["st_shndx"], function["st_value"], function["st_size"]
        code = elf.get_section(index).data()[start:start + size]
        if size % 4:
            raise ValueError("Unaligned function")
        relocations = {}
        for section in elf.iter_sections():
            if not isinstance(section, RelocationSection) or section["sh_info"] != index:
                continue
            table = elf.get_section(section["sh_link"])
            for rel in section.iter_relocations():
                offset = rel["r_offset"] - start
                if not 0 <= offset < size:
                    continue
                sym = table.get_symbol(rel["r_info_sym"])
                target_index, addend = sym["st_shndx"], rel["r_addend"]
                if isinstance(target_index, int) and elf.get_section(target_index).name.startswith(".rodata.str"):
                    data = elf.get_section(target_index).data()
                    pos = sym["st_value"] + addend
                    end = data.find(bytes(1), pos)
                    if end < 0:
                        raise ValueError("Unterminated string relocation")
                    target = ["string", data[pos:end].hex()]
                else:
                    target = ["symbol", sym.name, addend]
                relocations[offset] = [rel["r_info_type"], target]
        return list(struct.unpack("<" + "I" * (size // 4), code)), relocations


def compare(stock, candidate):
    a, ar = read_function(stock)
    b, br = read_function(candidate)
    # dprintk supplies __LINE__ in w3 immediately before _printk. Only
    # disregard a mov-immediate to w3 within three instructions of that call.
    line_offsets = set()
    for offset, (_, target) in ar.items():
        if target[:2] != ["symbol", "_printk"] or br.get(offset) != ar[offset]:
            continue
        possible = [p for p in range(max(0, offset - 12), offset, 4)
                    if p // 4 < len(a) and a[p // 4] & 0xffe0001f == 0x52800003]
        if len(possible) == 1:
            line_offsets.add(possible[0])
    differences, lines = [], []
    for i, (x, y) in enumerate(zip(a, b)):
        if x == y:
            continue
        offset = 4 * i
        if offset in line_offsets and y & 0xffe0001f == 0x52800003:
            lines.append({"offset": hex(offset), "stock": (x >> 5) & 0xffff,
                          "candidate": (y >> 5) & 0xffff})
        else:
            differences.append(hex(offset))
    relocation_differences = [hex(p) for p in sorted(ar.keys() | br.keys()) if ar.get(p) != br.get(p)]
    return {"function": NAME,
            "stock_sha256": hashlib.sha256(Path(stock).read_bytes()).hexdigest(),
            "candidate_sha256": hashlib.sha256(Path(candidate).read_bytes()).hexdigest(),
            "stock_size": len(a) * 4, "candidate_size": len(b) * 4,
            "printk_line_differences": lines, "other_instruction_differences": differences,
            "relocation_differences": relocation_differences,
            "match_ignoring_printk_lines": len(a) == len(b) and not differences and not relocation_differences,
            "scope": "One function only. Hardware behavior and whole-module equivalence are unverified."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True)
    parser.add_argument("--candidate", required=True)
    args = parser.parse_args()
    print(json.dumps(compare(args.stock, args.candidate), indent=2))


if __name__ == "__main__":
    main()
