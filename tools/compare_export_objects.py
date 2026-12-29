#!/usr/bin/env python3
"""Compare named exported data and its relocations to verified function targets."""
import argparse
import hashlib
import json
import re

from elftools.elf.elffile import ELFFile
from compare_module_runtime import inspect


def extract(path, name, inspection):
    with open(path, "rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64 ELF")
        symbols = [s for s in elf.get_section_by_name(".symtab").iter_symbols()
                   if s.name == name and s["st_info"]["type"] == "STT_OBJECT"
                   and isinstance(s["st_shndx"], int) and s["st_size"]]
        if len(symbols) != 1:
            raise ValueError("Expected one data object: " + name)
        symbol = symbols[0]
        index, start, size = symbol["st_shndx"], symbol["st_value"], symbol["st_size"]
        section = elf.get_section(index)
        data = section.data()[start:start + size]
        if len(data) != size:
            raise ValueError("Truncated data object: " + name)
        relocation_count = sum(
            1 for section in elf.iter_sections()
            if section["sh_type"] in ("SHT_RELA", "SHT_REL") and section["sh_info"] == index
            for rel in section.iter_relocations() if start <= rel["r_offset"] < start + size)
        section_name = elf.get_section(index).name
    pattern = re.compile(re.escape(name) + r"\+[0-9a-f]+$")
    relocations = sorted((section, source, kind, target)
                         for section, entries in inspection.items()
                         for source, kind, target in entries if pattern.fullmatch(source))
    if len(relocations) != relocation_count:
        raise ValueError("Incomplete object relocation coverage: " + name)
    return section_name, data, relocations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--object", nargs="+", required=True)
    parser.add_argument("--verified-functions", nargs="+", required=True)
    args = parser.parse_args()
    old, new = inspect(args.stock), inspect(args.candidate)
    results = {}
    for name in args.object:
        a, b = extract(args.stock, name, old), extract(args.candidate, name, new)
        if a != b:
            raise SystemExit("Object bytes or relocations differ: " + name)
        targets = set()
        for _, _, _, target in a[2]:
            match = re.fullmatch(r"([A-Za-z_][A-Za-z_0-9]*)\+0", target)
            if not match or match[1] not in args.verified_functions:
                raise SystemExit("Unverified object relocation target: " + target)
            targets.add(match[1])
        results[name] = {"sha256": hashlib.sha256(a[1]).hexdigest(),
                         "relocations": len(a[2]), "targets": sorted(targets)}
    print(json.dumps(results, sort_keys=True))


if __name__ == "__main__":
    main()
