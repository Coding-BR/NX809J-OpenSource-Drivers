#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare emitted AArch64 KCFI prefixes for stock soc_fan functions."""
import argparse
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile


def inspect(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64"
        symbols = list(elf.get_section_by_name(".symtab").iter_symbols())
        mapping = {(s["st_shndx"], s["st_value"]): s.name[1]
                   for s in symbols if s.name.startswith(("$d.", "$x."))}
        result = {}
        for sym in symbols:
            sec, offset = sym["st_shndx"], sym["st_value"]
            if sym["st_info"]["type"] != "STT_FUNC" or not isinstance(sec, int):
                continue
            if offset >= 4 and mapping.get((sec, offset - 4)) == "d" and mapping.get((sec, offset)) == "x":
                word = elf.get_section(sec).data()[offset - 4:offset]
                result[sym.name] = f"0x{int.from_bytes(word, 'little'):08x}"
            else:
                result[sym.name] = None
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = inspect(args.stock), inspect(args.candidate)
    tags = {n: tag for n, tag in stock.items() if tag is not None}
    differences = {n: [tag, candidate.get(n)] for n, tag in tags.items()
                   if candidate.get(n) != tag}
    assert tags
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          stock_prefixes=tags, matching=len(tags) - len(differences),
                          differences=differences,
                          stock_without_prefix=sorted(n for n in stock if stock[n] is None)), indent=2))
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
