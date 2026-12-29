#!/usr/bin/env python3
"""Compare AArch64 function bytes after resolving direct branches by target identity.

This diagnostic preserves every non-branch instruction. It does not establish
whole-module equivalence or replace relocation and data-section comparisons.
"""
import argparse
import hashlib
import json
import struct
from collections import defaultdict
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection


def inspect(path):
    with open(path, "rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64 ELF")
        functions, starts = {}, defaultdict(lambda: defaultdict(list))
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            idx = sym["st_shndx"]
            if sym["st_info"]["type"] == "STT_FUNC" and isinstance(idx, int) and sym["st_size"]:
                start, size = sym["st_value"], sym["st_size"]
                functions[sym.name] = (idx, start, size)
                starts[idx][start].append(sym.name)
        relocations = {}
        for section in elf.iter_sections():
            if not isinstance(section, RelocationSection):
                continue
            table = elf.get_section(section["sh_link"])
            for rel in section.iter_relocations():
                if rel["r_info_type"] in (282, 283):
                    sym = table.get_symbol(rel["r_info_sym"])
                    idx = sym["st_shndx"]
                    addend = rel["r_addend"]
                    if isinstance(idx, int):
                        aliases = starts[idx].get(sym["st_value"] + addend, [])
                        target = ("function", sorted(aliases)) if aliases else (
                            "section", elf.get_section(idx).name, sym["st_value"] + addend)
                    else:
                        target = ("external", sym.name, addend)
                    relocations[(section["sh_info"], rel["r_offset"])] = target
        result = {}
        for name, (idx, start, size) in functions.items():
            code = elf.get_section(idx).data()[start:start + size]
            if size % 4:
                continue
            instructions = []
            for offset, (word,) in zip(range(0, size, 4), struct.iter_unpack("<I", code)):
                if word & 0x7c000000 != 0x14000000:
                    instructions.append(("word", word))
                    continue
                target = relocations.get((idx, start + offset))
                if target is None:
                    imm = word & 0x03ffffff
                    if imm & 0x02000000:
                        imm -= 0x04000000
                    address = start + offset + imm * 4
                    aliases = starts[idx].get(address)
                    if aliases:
                        target = ("function", sorted(aliases))
                    elif start <= address < start + size:
                        target = ("within", address - start)
                    else:
                        # Keep the instruction unchanged when the target has no identity.
                        instructions.append(("word", word))
                        continue
                instructions.append(("branch", bool(word & 0x80000000), target))
            result[name] = {
                "size": size,
                "raw_sha256": hashlib.sha256(code).hexdigest(),
                "branch_normalized_sha256": hashlib.sha256(
                    json.dumps(instructions, separators=(",", ":")).encode()).hexdigest(),
            }
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True)
    parser.add_argument("--candidate", required=True)
    args = parser.parse_args()
    stock, candidate = inspect(args.stock), inspect(args.candidate)
    matches, raw_matches, unresolved = [], [], []
    for name, original in sorted(stock.items()):
        other = candidate.get(name)
        if other and original["raw_sha256"] == other["raw_sha256"]:
            raw_matches.append(name)
        if other and original["branch_normalized_sha256"] == other["branch_normalized_sha256"]:
            matches.append(name)
        else:
            unresolved.append(name)
    print(json.dumps({
        "scope": "Function bytes with direct branch targets normalized; other sections and behavior unverified.",
        "stock_functions": len(stock), "candidate_functions": len(candidate),
        "raw_matches": len(raw_matches), "branch_normalized_matches": len(matches),
        "branch_only_matches": sorted(set(matches) - set(raw_matches)),
        "unresolved_functions": unresolved,
    }, indent=2))


if __name__ == "__main__":
    main()
