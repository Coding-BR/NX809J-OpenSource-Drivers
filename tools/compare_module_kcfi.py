#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare emitted AArch64 KCFI prefixes on shared named module functions."""
import argparse
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile


def inspect(path):
    tags = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64":
            raise ValueError("Expected an AArch64 ELF")
        symbols = list(elf.get_section_by_name(".symtab").iter_symbols())
        mappings = {(s["st_shndx"], s["st_value"]): s.name[1]
                    for s in symbols if s.name.startswith(("$d.", "$x."))}
        for symbol in symbols:
            if symbol["st_info"]["type"] != "STT_FUNC" or not isinstance(symbol["st_shndx"], int):
                continue
            section, offset = symbol["st_shndx"], symbol["st_value"]
            if offset >= 4 and mappings.get((section, offset - 4)) == "d" and mappings.get((section, offset)) == "x":
                data = elf.get_section(section).data()
                tags[symbol.name] = f"0x{int.from_bytes(data[offset-4:offset], 'little'):08x}"
    return tags



def inspect_typeids(path):
    """Read absolute KCFI type IDs emitted for indirect-call targets."""
    result = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64":
            raise ValueError("Expected an AArch64 ELF")
        for symbol in elf.get_section_by_name(".symtab").iter_symbols():
            if not symbol.name.startswith("__kcfi_typeid_"):
                continue
            if symbol["st_shndx"] != "SHN_ABS" or symbol.name in result:
                raise ValueError("Unexpected type ID symbol " + symbol.name)
            result[symbol.name] = f"0x{symbol['st_value']:08x}"
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--typeids", action="store_true", help="Also compare absolute KCFI type IDs")
    args = parser.parse_args()
    stock, candidate = inspect(args.stock), inspect(args.candidate)
    shared = sorted(stock.keys() & candidate.keys())
    differences = {n: [stock[n], candidate[n]] for n in shared if stock[n] != candidate[n]}
    report = dict(
        stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        stock_tag_count=len(stock), candidate_tag_count=len(candidate),
        shared_tag_count=len(shared), shared_tags={n: stock[n] for n in shared},
        differences=differences, stock_only=sorted(stock.keys() - candidate.keys()),
        candidate_only=sorted(candidate.keys() - stock.keys()),
        scope="Only named functions with identifiable prefixes in both ELF files are compared.",
    )
    typeid_failure = False
    if args.typeids:
        old, new = inspect_typeids(args.stock), inspect_typeids(args.candidate)
        report["typeids"] = {"stock": old, "candidate": new,
                             "match": bool(old) and old == new}
        typeid_failure = not report["typeids"]["match"]
    print(json.dumps(report, indent=2))
    if not shared or differences or typeid_failure:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
