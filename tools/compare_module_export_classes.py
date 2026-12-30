#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare exported kernel symbol names and GPL export classes in two ELF files."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from elftools.elf.elffile import ELFFile


def inspect(path):
    exports = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64":
            raise ValueError("Expected an AArch64 ELF")
        symbols = elf.get_section_by_name(".symtab")
        if symbols is None:
            raise ValueError("Missing symbol table")
        for symbol in symbols.iter_symbols():
            index = symbol["st_shndx"]
            if not symbol.name.startswith("__ksymtab_") or not isinstance(index, int):
                continue
            section = elf.get_section(index).name
            match = re.fullmatch(r"_+ksymtab(_gpl)?(?:\\+.*)?", section)
            if match:
                exports[symbol.name.removeprefix("__ksymtab_")] = (
                    "EXPORT_SYMBOL_GPL" if match.group(1) else "EXPORT_SYMBOL"
                )
    if not exports:
        raise ValueError("No kernel exports found")
    return exports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = inspect(args.stock), inspect(args.candidate)
    report = {
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "stock": stock,
        "candidate": candidate,
        "match": stock == candidate,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    if not report["match"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
