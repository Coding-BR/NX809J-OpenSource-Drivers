#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the numbered local BSS object in the SoftAP channel callback."""
import argparse
import ast
import json
from pathlib import Path
import re

from elftools.elf.elffile import ELFFile
from compare_qcacld3_relocations import digest, read_elf

FUNCTION = "hdd_softap_set_channel_change"
PREFIX = FUNCTION + ".__last_ticks."


def object_info(path):
    with path.open("rb") as f:
        elf = ELFFile(f)
        syms = [s for s in elf.get_section_by_name(".symtab").iter_symbols()
                if re.fullmatch(re.escape(PREFIX) + r"\d+", s.name)]
        if len(syms) != 1:
            raise ValueError("Ambiguous numbered BSS object")
        sym = syms[0]
        idx = sym["st_shndx"]
        if not isinstance(idx, int):
            raise ValueError("Undefined BSS object")
        section = elf.get_section(idx)
        if (sym["st_info"]["type"] != "STT_OBJECT" or sym["st_info"]["bind"] != "STB_LOCAL"
                or section.name != ".bss" or section["sh_type"] != "SHT_NOBITS"
                or section["sh_flags"] & 3 != 3 or not sym["st_size"]):
            raise ValueError("Unexpected numbered object layout")
        return sym.name, sym["st_size"]


def prove(stock, candidate):
    old, old_size = object_info(stock)
    new, new_size = object_info(candidate)
    if old_size != new_size:
        raise ValueError("BSS object size differs")
    x = read_elf(stock, [FUNCTION])["explanations"][FUNCTION]
    y = read_elf(candidate, [FUNCTION])["explanations"][FUNCTION]
    if len(x) != 1 or len(y) != 1 or x[0][0] != y[0][0]:
        raise ValueError("Function bytes differ")
    def normalize(refs, name):
        result = []
        for pos, typ, text in refs:
            target = ast.literal_eval(text)
            if len(target) == 4 and target[:3] == ("named", ".bss", name):
                target = ("numbered_local_bss", target[3])
            result.append((pos, typ, target))
        return result
    a, b = normalize(x[0][1], old), normalize(y[0][1], new)
    count = sum(dst[0] == "numbered_local_bss" for _, _, dst in a)
    return dict(stock_sha256=digest(stock), candidate_sha256=digest(candidate), function=FUNCTION,
                stock_object=old, candidate_object=new, object_bytes=old_size,
                normalized_references=count, match=bool(count and a == b),
                limitation="Checks this local zero-initialized object and direct function references only.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    result = prove(a.stock, a.candidate)
    with a.output.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
