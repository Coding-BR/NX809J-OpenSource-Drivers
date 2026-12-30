#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare linked offline MSM performance metadata and function bytes."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from compare_all_function_symbols import inspect


def run(*args):
    return subprocess.check_output(args, text=True).strip()


def versions(path, option):
    return {name: crc.lower() for crc, name in
            (line.split() for line in run("modprobe", option, str(path)).splitlines())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    a = parser.parse_args()
    old, new = inspect(a.stock), inspect(a.candidate)
    report = {"scope": "Offline linked metadata and raw function comparison. Runtime is separate.",
              "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "functions": {"stock": sum(old.values()), "candidate": sum(new.values()),
                            "raw_matches": sum((old & new).values())},
              "metadata": {}, "versions": {}}
    for key in ("name", "license", "depends", "vermagic", "alias"):
        x, y = [run("modinfo", "-F", key, str(p)) for p in (a.stock, a.candidate)]
        report["metadata"][key] = {"match": x == y, "stock": x, "candidate": y}
    for key, option in (("imports", "--show-modversions"), ("exports", "--show-exports")):
        x, y = [versions(p, option) for p in (a.stock, a.candidate)]
        report["versions"][key] = {"stock": len(x), "candidate": len(y),
                                  "matches": sum(y.get(n) == c for n, c in x.items()),
                                  "stock_only": sorted(x.keys() - y.keys()),
                                  "candidate_only": sorted(y.keys() - x.keys()),
                                  "mismatches": sorted(n for n in x.keys() & y.keys() if x[n] != y[n])}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report["versions"], sort_keys=True))
    return int(any(not v["match"] for v in report["metadata"].values()) or
               any(v["stock"] != v["matches"] or v["candidate"] != v["matches"]
                   for v in report["versions"].values()))


if __name__ == "__main__":
    raise SystemExit(main())
