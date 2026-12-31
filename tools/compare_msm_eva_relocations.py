#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected relocations using verified anonymous constant ranges."""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from elftools.elf.elffile import ELFFile

SECTIONS = (".rela.text", ".rela.init.text", ".rela.exit.text", ".rela.data")
MAP = Path(__file__).resolve().parents[1] / "references/nx809j-msm-eva-source-abi/rodata-ranges.json"


def read_constants(path):
    with open(path, "rb") as f:
        elf = ELFFile(f)
        data = elf.get_section_by_name(".rodata").data()
        rel = elf.get_section_by_name(".rela.rodata")
        offsets = [r["r_offset"] for r in rel.iter_relocations()] if rel else []
        return data, offsets


def verify_ranges(stock, candidate, ranges):
    a, ra = read_constants(stock)
    b, rb = read_constants(candidate)
    result = []
    for r in ranges:
        x, y, size = r["stock_offset"], r["candidate_offset"], r["size"]
        if size <= 0 or x + size > len(a) or y + size > len(b):
            raise ValueError("Invalid constant range")
        if a[x:x+size] != b[y:y+size] or any(x <= o < x+size for o in ra) or any(y <= o < y+size for o in rb):
            raise ValueError("Constant range differs or contains relocations: " + r["note"])
        result.append({**r, "sha256": hashlib.sha256(a[x:x+size]).hexdigest()})
    return result


def inspect(path, ranges, side):
    with open(path, "rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        symbols = {}
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            idx, size = sym["st_shndx"], sym["st_size"]
            if isinstance(idx, int) and size and sym["st_info"]["type"] in ("STT_FUNC", "STT_OBJECT"):
                symbols.setdefault(idx, []).append((sym["st_value"], size, sym.name))
        for items in symbols.values():
            items.sort(key=lambda v: v[1])

        @lru_cache(maxsize=None)
        def identity(idx, offset):
            sec = elf.get_section(idx)
            if sec.name == ".rodata":
                for r in ranges:
                    start = r[side + "_offset"]
                    if start <= offset < start + r["size"]:
                        return "constant:" + str(r["stock_offset"] + offset - start)
            for start, size, name in symbols.get(idx, []):
                if start <= offset < start + size:
                    return name + "+" + format(offset-start, "x")
            if sec.name in (".rodata.str1.1", "__tracepoints_strings") and 0 <= offset < sec["sh_size"]:
                data = sec.data()
                end = data.find(b"\0", offset)
                if end >= offset:
                    return "string:" + data[offset:end].hex()
            return sec.name + "+" + format(offset, "x")

        result = {}
        for name in SECTIONS:
            sec = elf.get_section_by_name(name)
            values = Counter()
            if sec:
                table, idx = elf.get_section(sec["sh_link"]), sec["sh_info"]
                for rel in sec.iter_relocations():
                    sym = table.get_symbol(rel["r_info_sym"])
                    target_idx, addend = sym["st_shndx"], rel["r_addend"]
                    target = (identity(target_idx, sym["st_value"] + addend) if isinstance(target_idx, int)
                              else sym.name + "+" + format(addend, "x"))
                    values[(identity(idx, rel["r_offset"]), rel["r_info_type"], target)] += 1
            result[name] = values
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    ranges = json.loads(MAP.read_text())
    verified = verify_ranges(args.stock, args.candidate, ranges)
    a, b = inspect(args.stock, ranges, "stock"), inspect(args.candidate, ranges, "candidate")
    sections = {}
    for name in SECTIONS:
        sections[name] = {"match": a[name] == b[name], "stock_count": sum(a[name].values()),
                          "candidate_count": sum(b[name].values()),
                          "stock_only": list((a[name] - b[name]).elements()),
                          "candidate_only": list((b[name] - a[name]).elements())}
    print(json.dumps({"match": all(s["match"] for s in sections.values()), "ranges": verified,
                      "sections": sections, "scope": "Selected relocations only. Other ELF sections remain unverified."},
                     indent=2))


if __name__ == "__main__":
    main()
