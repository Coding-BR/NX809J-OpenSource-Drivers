#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Record module metadata and named-function coverage for offline review."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from elftools.elf.elffile import ELFFile


def inspect(path):
    fields = {}
    for key in ("name", "depends", "alias", "license", "vermagic"):
        fields[key] = subprocess.check_output(
            ["modinfo", "-F", key, str(path)], text=True).strip().splitlines()
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64"
        functions = sorted({
            sym.name for sym in elf.get_section_by_name(".symtab").iter_symbols()
            if sym.name and sym["st_info"]["type"] == "STT_FUNC"
            and isinstance(sym["st_shndx"], int) and sym["st_size"] > 0
        })
    return {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "metadata": fields, "functions": functions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = inspect(args.stock), inspect(args.candidate)
    missing = sorted(set(stock["functions"]) - set(candidate["functions"]))
    equal = {k: stock["metadata"][k] == candidate["metadata"][k]
             for k in stock["metadata"]}
    print(json.dumps({"stock": stock, "candidate": candidate,
                      "metadata_equal": equal, "missing_named_functions": missing}, indent=2))
    if missing or not all(equal[k] for k in ("name", "depends", "alias", "license")):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
