#!/usr/bin/env python3
"""Compare ordinary and GPL-only kernel export classes in ELF modules."""
import argparse
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile


def inspect(path):
    with path.open("rb") as f:
        elf = ELFFile(f)
        table = elf.get_section_by_name(".symtab")
        if table is None:
            raise ValueError("Missing symbol table")
        result = {}
        for sym in table.iter_symbols():
            idx = sym["st_shndx"]
            if not sym.name.startswith("__ksymtab_") or not isinstance(idx, int):
                continue
            section = elf.get_section(idx).name
            if section not in ("__ksymtab", "__ksymtab_gpl"):
                continue
            result[sym.name.removeprefix("__ksymtab_")] = section
        return dict(sorted(result.items()))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--candidate", required=True, type=Path)
    a = p.parse_args()
    old, new = inspect(a.stock), inspect(a.candidate)
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(a.stock), "candidate_sha256": digest(a.candidate),
                      "match": old == new, "stock": old, "candidate": new}, indent=2))
    if old != new: raise SystemExit(1)


if __name__ == "__main__":
    main()
