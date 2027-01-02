#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ARM64 function words and resolved relocations in an IPA late-init probe."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection


def inspect(path, names=None):
    result = {}
    with Path(path).open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        symbols = elf.get_section_by_name(".symtab")
        objects = {}
        for sym in symbols.iter_symbols():
            index, size = sym["st_shndx"], sym["st_size"]
            if isinstance(index, int) and size and sym["st_info"]["type"] == "STT_OBJECT":
                objects.setdefault(index, []).append((sym["st_value"], size, sym.name))
        relocations = {}
        for section in elf.iter_sections():
            if not isinstance(section, RelocationSection):
                continue
            table = elf.get_section(section["sh_link"])
            for rel in section.iter_relocations():
                sym = table.get_symbol(rel["r_info_sym"])
                index = sym["st_shndx"]
                addend = rel["r_addend"]
                if isinstance(index, int):
                    target = elf.get_section(index)
                    offset = sym["st_value"] + addend
                    if target.name == ".rodata.str1.1":
                        data = target.data()
                        end = data.find(b"\0", offset)
                        if not 0 <= offset <= end:
                            raise ValueError("Invalid string relocation")
                        identity = "string:" + data[offset:end].hex()
                    else:
                        identity = (sym.name or target.name) + f"{addend:+x}"
                        if not sym.name:
                            for start, size, name in sorted(objects.get(index, []), key=lambda x: x[1]):
                                if start <= offset < start + size:
                                    identity = name + f"{offset - start:+x}"
                                    break
                else:
                    identity = sym.name + f"{addend:+x}"
                relocations[(section["sh_info"], rel["r_offset"])] = [rel["r_info_type"], identity]
        for sym in symbols.iter_symbols():
            index, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
            if sym["st_info"]["type"] != "STT_FUNC" or not isinstance(index, int) or not size:
                continue
            if names is not None and sym.name not in names:
                continue
            if size % 4:
                raise ValueError("Unaligned function")
            code = elf.get_section(index).data()[start:start + size]
            words = list(struct.unpack("<" + "I" * (size // 4), code))
            refs = {i: relocations[(index, start + 4 * i)] for i in range(len(words))
                    if (index, start + 4 * i) in relocations}
            result[sym.name] = (words, refs)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--function", action="append", help="Restrict comparison to a named function")
    args = parser.parse_args()
    names = set(args.function) if args.function else None
    stock, candidate = inspect(args.stock, names), inspect(args.candidate, names)
    if names and not names <= stock.keys() & candidate.keys():
        raise SystemExit("Requested function missing from one of the objects")
    functions = {}
    for name in sorted(stock.keys() | candidate.keys()):
        a, b = stock.get(name), candidate.get(name)
        differences = []
        if a and b:
            for i in range(max(len(a[0]), len(b[0]))):
                x = [f"{a[0][i]:08x}", a[1].get(i)] if i < len(a[0]) else None
                y = [f"{b[0][i]:08x}", b[1].get(i)] if i < len(b[0]) else None
                if x != y:
                    differences.append({"offset": 4 * i, "stock": x, "candidate": y})
        functions[name] = {
            "stock_bytes": len(a[0]) * 4 if a else None,
            "candidate_bytes": len(b[0]) * 4 if b else None,
            "normalized_words_match": bool(a and b and not differences),
            "differences": differences,
        }
    print(json.dumps({
        "stock_sha256": hashlib.sha256(Path(args.stock).read_bytes()).hexdigest(),
        "candidate_object_sha256": hashlib.sha256(Path(args.candidate).read_bytes()).hexdigest(),
        "functions": functions,
    }, indent=2))


if __name__ == "__main__":
    main()
