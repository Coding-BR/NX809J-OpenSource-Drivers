#!/usr/bin/env python3
"""Compare ARM64 function sizes and direct external branch targets in two modules."""
import argparse
from collections import Counter
import hashlib
import json
import struct
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection

def inspect(path):
    with open(path, "rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64 ELF")
        symbols = elf.get_section_by_name(".symtab")
        functions = {}
        for sym in symbols.iter_symbols():
            idx = sym["st_shndx"]
            if sym["st_info"]["type"] == "STT_FUNC" and isinstance(idx, int) and sym["st_size"]:
                functions[sym.name] = (idx, sym["st_value"], sym["st_size"])
        branches = {name: Counter() for name in functions}
        for section in elf.iter_sections():
            if not isinstance(section, RelocationSection):
                continue
            target_idx = section["sh_info"]
            symtab = elf.get_section(section["sh_link"])
            for rel in section.iter_relocations():
                if rel["r_info_type"] not in (282, 283):
                    continue
                target = symtab.get_symbol(rel["r_info_sym"])
                if target["st_shndx"] != "SHN_UNDEF":
                    continue
                for name, (idx, start, size) in functions.items():
                    if idx == target_idx and start <= rel["r_offset"] < start + size:
                        branches[name][target.name] += 1
        result = {}
        for name, (idx, start, size) in functions.items():
            code = elf.get_section(idx).data()[start:start + size]
            words = [x[0] for x in struct.iter_unpack("<I", code)]
            result[name] = {
                "size": size, "raw_sha256": hashlib.sha256(code).hexdigest(),
                "indirect_calls": sum((w & 0xfffffc1f) == 0xd63f0000 for w in words),
                "external_branches": dict(sorted(branches[name].items())),
            }
        return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True)
    p.add_argument("--candidate", required=True)
    a = p.parse_args()
    stock, candidate = inspect(a.stock), inspect(a.candidate)
    result = {}
    for name in sorted(stock.keys() | candidate.keys()):
        x, y = stock.get(name), candidate.get(name)
        result[name] = {
            "stock": x, "candidate": y,
            "direct_external_branches_match": bool(x and y and x["external_branches"] == y["external_branches"]),
            "indirect_call_count_matches": bool(x and y and x["indirect_calls"] == y["indirect_calls"]),
        }
    print(json.dumps(result, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
