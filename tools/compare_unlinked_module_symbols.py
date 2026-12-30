#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare a compiled module object with a stock module before modpost."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def output(*command):
    return subprocess.check_output(command, text=True, stderr=subprocess.PIPE)


def undefined(path):
    return {line.split()[-1] for line in output("nm", "-u", str(path)).splitlines()
            if line.split()}


def object_exports(path):
    symbols = {line.split()[-1] for line in output("nm", "-a", str(path)).splitlines()
               if line.split()}
    prefixes = ("__export_symbol_", "__ksymtab_")
    return {symbol[len(prefix):] for symbol in symbols for prefix in prefixes
            if symbol.startswith(prefix) and symbol != "__ksymtab_strings"}


def difference(stock, candidate):
    return {"stock_count": len(stock), "candidate_count": len(candidate),
            "stock_only": sorted(stock - candidate), "candidate_only": sorted(candidate - stock)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--object", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    stock_imports, candidate_imports = undefined(args.stock), undefined(args.object)
    linker_symbols = sorted((stock_imports | candidate_imports) & {"__this_module"})
    stock_imports.difference_update(linker_symbols)
    candidate_imports.difference_update(linker_symbols)
    stock_exports = {line.split()[1] for line in output(
        "modprobe", "--show-exports", str(args.stock)).splitlines() if len(line.split()) == 2}
    report = {
        "scope": "Symbol inventory only; does not establish CRC, runtime or hardware equivalence.",
        "stock_sha256": sha256(args.stock), "object_sha256": sha256(args.object),
        "linker_symbols_excluded": linker_symbols,
        "imports": difference(stock_imports, candidate_imports),
        "exports": difference(stock_exports, object_exports(args.object)),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
