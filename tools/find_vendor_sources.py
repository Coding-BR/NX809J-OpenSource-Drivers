#!/usr/bin/env python3
"""Find vendor C files with names matching inventoried modules.

Name matches are leads only. Composite modules require Kbuild review.
"""
import argparse
import csv
import json
import os
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vendor", type=Path, required=True)
    parser.add_argument("--inventory", type=Path, required=True)
    args = parser.parse_args()
    with args.inventory.open(newline="") as f:
        modules = {Path(row["file"]).stem.replace("-", "_"): row["file"] for row in csv.DictReader(f)}
    found = {}
    for root, dirs, files in os.walk(args.vendor):
        dirs[:] = sorted(d for d in dirs if d not in (".git", "out", "build"))
        for file in sorted(files):
            if file.endswith(".c") and (name := Path(file).stem.replace("-", "_")) in modules:
                found.setdefault(modules[name], []).append(str((Path(root) / file).relative_to(args.vendor)))
    print(json.dumps({"scope": "Exact normalized C filename matches only; inspect Kbuild for composite modules",
                      "matches": found}, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
