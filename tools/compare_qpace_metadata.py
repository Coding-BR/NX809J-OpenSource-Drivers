#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare QPaCE module metadata and named function coverage."""
import argparse
import json
from pathlib import Path
import subprocess
from elftools.elf.elffile import ELFFile


def inspect(path):
    info = {}
    for line in subprocess.check_output(["modinfo", str(path)], text=True).splitlines():
        key, value = line.split(":", 1)
        info.setdefault(key, []).append(value.strip())
    with path.open("rb") as f:
        elf = ELFFile(f)
        funcs = sorted({s.name for s in elf.get_section_by_name(".symtab").iter_symbols()
                        if s["st_info"]["type"] == "STT_FUNC"
                        and isinstance(s["st_shndx"], int) and s["st_size"]})
    return info, funcs


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    a, fa = inspect(args.stock)
    b, fb = inspect(args.candidate)
    keys = ("name", "license", "depends", "alias", "vermagic")
    print(json.dumps({"metadata": {k: {"stock": a.get(k, []), "candidate": b.get(k, []),
                                      "match": a.get(k, []) == b.get(k, [])} for k in keys},
                      "stock_function_names": fa, "candidate_function_names": fb,
                      "missing_stock_names": sorted(set(fa) - set(fb)),
                      "shared_names": len(set(fa) & set(fb))}, indent=2))


if __name__ == "__main__":
    main()
