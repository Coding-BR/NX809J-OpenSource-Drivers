#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize independently compiled PMIC debug-information variants."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def versions(path, option):
    result = subprocess.run(["modprobe", option, str(path)], capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr)
    return {name: crc for crc, name in (line.split() for line in result.stdout.splitlines())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--builds", type=Path, required=True)
    parser.add_argument("--stock", type=Path, required=True)
    args = parser.parse_args()
    stock_exports = versions(args.stock, "--show-exports")
    stock_imports = versions(args.stock, "--show-modversions")
    results = {}
    for mode in ("baseline", "standalone", "alltypes"):
        d = args.builds / mode
        ko = d / "qti_pmic_glink.ko"
        functions = json.loads((d / "functions.json").read_text())
        runtime = json.loads((d / "runtime.json").read_text())
        kcfi = json.loads((d / "kcfi.json").read_text())
        exports = versions(ko, "--show-exports")
        results[mode] = {
            "ko_sha256": hashlib.sha256(ko.read_bytes()).hexdigest(),
            "imports_match": versions(ko, "--show-modversions") == stock_imports,
            "function_count": len(functions),
            "matching_raw_functions": sum(bool(v["stock"] and v["candidate"] and
                v["direct_external_branches_match"] and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"])
                for v in functions.values()),
            "normalized_runtime_match": runtime["object_normalized_match"],
            "kcfi_matches": {k: v["match"] for k, v in kcfi.items()},
            "exports": exports,
            "export_differences": {n: {"stock": stock_exports.get(n), "candidate": exports.get(n)}
                                   for n in sorted(set(stock_exports) | set(exports))
                                   if stock_exports.get(n) != exports.get(n)},
        }
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "stock_exports": stock_exports, "variants": results,
                      "scope": "Compiler debug information experiments only. No module was loaded."},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
