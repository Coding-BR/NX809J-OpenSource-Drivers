#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare an offline SYNX candidate with stock and the KGSL import CRCs."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

from compare_all_function_symbols import inspect


def versions(path, flag):
    lines = subprocess.check_output(["modprobe", flag, str(path)], text=True).splitlines()
    return {name: crc.lower() for crc, name in (line.split() for line in lines)}


def undefined(path):
    lines = subprocess.check_output(["llvm-nm", "-u", str(path)], text=True).splitlines()
    return {line.split()[-1] for line in lines if line.split()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("candidate-dir", "stock-synx", "stock-kgsl", "report"):
        p.add_argument("--" + arg, type=Path, required=True)
    args = p.parse_args()
    candidate = args.candidate_dir / "synx-driver.o"
    exports = {}
    for cmd in sorted((args.candidate_dir / "msm/synx").glob(".*.o.cmd")):
        for name, crc in re.findall(r"^#SYMVER (\S+) (0x[0-9a-fA-F]+)$", cmd.read_text(), re.M):
            if name in exports and exports[name] != crc.lower():
                raise SystemExit("Conflicting generated CRC: " + name)
            exports[name] = crc.lower()
    original = versions(args.stock_synx, "--show-exports")
    kgsl = versions(args.stock_kgsl, "--show-modversions")
    a, b = inspect(args.stock_synx), inspect(candidate)
    stock_names, candidate_names = undefined(args.stock_synx), undefined(candidate)
    report = {
        "scope": "offline composite object only; no module load or hardware validation",
        "profile": "CONFIG_QTI_HW_FENCE=1; CONFIG_QCOM_RPROC_COMMON_MODULE=1; CONFIG_EXTENSIBLE_GLCOREDATA=1",
        "candidate_sha256": hashlib.sha256(candidate.read_bytes()).hexdigest(),
        "stock_sha256": hashlib.sha256(args.stock_synx.read_bytes()).hexdigest(),
        "stock_kgsl_sha256": hashlib.sha256(args.stock_kgsl.read_bytes()).hexdigest(),
        "functions": {"stock": sum(a.values()), "candidate": sum(b.values()),
                      "raw_matching_name_size_bytes": sum((a & b).values())},
        "exports": {
            "matching": sorted(n for n, c in original.items() if exports.get(n) == c),
            "mismatching": {n: {"stock": c, "candidate": exports[n]} for n, c in sorted(original.items())
                            if n in exports and exports[n] != c},
            "missing": sorted(set(original) - set(exports)),
            "candidate_only": {n: exports[n] for n in sorted(set(exports) - set(original))},
        },
        "kgsl_synx_imports": {n: {"kgsl": kgsl[n], "stock_provider": original.get(n),
                                  "candidate_provider": exports.get(n)}
                              for n in sorted(set(kgsl) & set(original))},
        "undefined": {"stock": len(stock_names), "candidate": len(candidate_names),
                      "stock_only": sorted(stock_names - candidate_names),
                      "candidate_only": sorted(candidate_names - stock_names)},
    }
    args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"functions": report["functions"], "matching_exports": len(report["exports"]["matching"]),
                      "mismatching_exports": len(report["exports"]["mismatching"])}, sort_keys=True))


if __name__ == "__main__":
    main()
