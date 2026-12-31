#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the bounded WMM callback jump table and its direct instructions."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from compare_qcacld3_control_flow import canonicalize, inspect
from compare_qcacld3_relocations import digest, read_elf

NAME = "hdd_wmm_sme_callback"
ENTRIES = 208
BASE = 0xd0


def allocation_line(path, objdump):
    name, offset = "hdd_wmm_addts", 0x104
    explanations = read_elf(path, [name])["explanations"]
    start, instructions, refs = inspect(path, name, objdump, explanations)
    target = refs.get(offset + 4)
    if not target or target[0] != 283 or ast.literal_eval(target[1])[2] != "__qdf_mem_malloc":
        raise ValueError("Unexpected WMM allocation call")
    with path.open("rb") as f:
        elf = ELFFile(f)
        sym = (elf.get_section_by_name(".symtab").get_symbol_by_name(name) or [])[0]
        word = struct.unpack_from("<I", elf.get_section(sym["st_shndx"]).data(), start + offset)[0]
        if word & 0xffe0001f != 0x52800002:
            raise ValueError("Unexpected WMM line argument")
    instructions[offset] = ("mov", "w2, #0x0")
    return (start, instructions, refs), (word >> 5) & 0xffff


def table(path, objdump):
    explanations = read_elf(path, [NAME])["explanations"]
    info = inspect(path, NAME, objdump, explanations)
    start, instructions, refs = info
    targets = {ast.literal_eval(dst)[2] for typ, dst in refs.values()
               if typ in (275, 277) and ast.literal_eval(dst)[:2] == ("unresolved", ".rodata")}
    if len(targets) != 1:
        raise ValueError("Unexpected WMM table references")
    offset = targets.pop()
    with path.open("rb") as f:
        elf = ELFFile(f)
        sym = (elf.get_section_by_name(".symtab").get_symbol_by_name(NAME) or [])[0]
        code = elf.get_section(sym["st_shndx"]).data()[start:start + sym["st_size"]]
        expected = {0xac: 0x71033edf, 0xc4: 0x7868792b, 0xc8: 0x8b0b094a, 0xcc: 0xd61f0140}
        if any(struct.unpack_from("<I", code, pos)[0] != word for pos, word in expected.items()):
            raise ValueError("Unexpected WMM index or branch instructions")
        idx = elf.get_section_index(".rodata")
        data = elf.get_section(idx).data()[offset:offset + ENTRIES * 2]
        if len(data) != ENTRIES * 2:
            raise ValueError("Truncated WMM table")
        for sec in elf.iter_sections():
            if sec["sh_type"] == "SHT_RELA" and sec["sh_info"] == idx:
                if any(offset <= r["r_offset"] < offset + len(data) for r in sec.iter_relocations()):
                    raise ValueError("Relocated WMM table")
        if not all(BASE + 4 * v < len(code) for v in struct.unpack("<208H", data)):
            raise ValueError("WMM table target outside function")
    normalized = {pos: (typ, repr(("verified_wmm_table",)) if
                         ast.literal_eval(dst) == ("unresolved", ".rodata", offset) else dst)
                  for pos, (typ, dst) in refs.items()}
    return offset, data, (start, instructions, normalized)


def prove(stock, candidate, objdump):
    x, a, left = table(stock, objdump)
    y, b, right = table(candidate, objdump)
    match = a == b and canonicalize(left, NAME, None, True) == canonicalize(right, NAME, None, False)
    la, old_line = allocation_line(stock, objdump)
    lb, new_line = allocation_line(candidate, objdump)
    line_match = canonicalize(la, "hdd_wmm_addts", None, True) == canonicalize(
        lb, "hdd_wmm_addts", None, False)
    return dict(stock_sha256=digest(stock), candidate_sha256=digest(candidate), function=NAME,
                stock_offset=x, candidate_offset=y, entries=ENTRIES, entry_bytes=2,
                table_sha256=hashlib.sha256(a).hexdigest(), symbolic_instructions_match=match,
                allocation_line=dict(function="hdd_wmm_addts", stock=old_line, candidate=new_line,
                                     symbolic_instructions_match=line_match),
                limitation="The indexed jump table and direct instructions were checked. "
                           "Transitive data and runtime behavior remain unverified.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--objdump", default="llvm-objdump")
    a = p.parse_args()
    result = prove(a.stock, a.candidate, a.objdump)
    with a.output.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
