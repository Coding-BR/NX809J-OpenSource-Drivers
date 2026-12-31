#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the ARM64 SYNX client-to-core lookup and its anonymous table."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection

NAME = "synx_util_map_client_id_to_core"


def inspect(path):
    with Path(path).open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian or elf["e_type"] != "ET_REL":
            raise ValueError("Expected little-endian AArch64 relocatable ELF")
        function = next(s for s in elf.get_section_by_name(".symtab").iter_symbols() if s.name == NAME)
        idx, start, size = function["st_shndx"], function["st_value"], function["st_size"]
        if size != 32:
            raise ValueError("Unexpected lookup function size")
        words = struct.unpack("<8I", elf.get_section(idx).data()[start:start + size])
        # cmp w0, #N; b.hi default; adrp x8; add x8,x8; indexed ldr;
        # ret; mov w0,#default; ret. Reject other compiler shapes.
        if (words[0] & 0xffc003ff != 0x7100001f or
                words[1] != 0x540000a8 or words[2] & 0x9f00001f != 0x90000008 or
                words[3] & 0xffc003ff != 0x91000108 or
                words[4:6] != (0xb8605900, 0xd65f03c0) or
                words[6] & 0xffe0001f != 0x52800000 or words[7] != 0xd65f03c0):
            raise ValueError("Unexpected lookup instruction shape")
        maximum = (words[0] >> 10) & 0xfff
        if maximum > 255:
            raise ValueError("Unexpected lookup bound")
        refs = {}
        for section in elf.iter_sections():
            if not isinstance(section, RelocationSection) or section["sh_info"] != idx:
                continue
            symtab = elf.get_section(section["sh_link"])
            for rel in section.iter_relocations():
                offset = rel["r_offset"] - start
                if 0 <= offset < size:
                    sym = symtab.get_symbol(rel["r_info_sym"])
                    refs[offset] = (rel["r_info_type"], sym["st_shndx"],
                                    sym["st_value"] + rel["r_addend"])
        if set(refs) != {8, 12} or refs[8][0] != 275 or refs[12][0] != 277 or refs[8][1:] != refs[12][1:]:
            raise ValueError("Unexpected table relocations")
        _, table_idx, offset = refs[8]
        if not isinstance(table_idx, int) or elf.get_section(table_idx).name != ".rodata":
            raise ValueError("Expected read-only lookup data")
        data = elf.get_section(table_idx).data()
        count = maximum + 1
        if offset < 0 or offset + 4 * count > len(data):
            raise ValueError("Lookup extends beyond section")
        values = struct.unpack_from("<" + "I" * count, data, offset)
        return {"bound": maximum, "default": (words[6] >> 5) & 0xffff,
                "values": list(values), "instructions": list(words)}


def compare(stock, candidate):
    a, b = inspect(stock), inspect(candidate)
    return {"function": NAME,
            "stock_sha256": hashlib.sha256(Path(stock).read_bytes()).hexdigest(),
            "candidate_sha256": hashlib.sha256(Path(candidate).read_bytes()).hexdigest(),
            "stock_bound": a["bound"], "candidate_bound": b["bound"],
            "stock_default": a["default"], "candidate_default": b["default"],
            "stock_values": a["values"], "candidate_values": b["values"],
            "instruction_words_match": a["instructions"] == b["instructions"],
            "table_match": a["values"] == b["values"],
            "match": a == b,
            "scope": "One recognized ARM64 lookup function and its bounded table only."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True)
    parser.add_argument("--candidate", required=True)
    args = parser.parse_args()
    print(json.dumps(compare(args.stock, args.candidate), indent=2))


if __name__ == "__main__":
    main()
