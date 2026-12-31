#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Make a boot manifest after checking the stock union against the NX809J inventory."""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("inventory", "stock-dir", "union-manifest", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    union = json.loads(a.union_manifest.read_text())["modules"]
    with a.inventory.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    entries = []
    seen = set()
    for row in rows:
        name, expected = row["file"], row["sha256"]
        if Path(name).name != name or name in seen:
            raise SystemExit("Invalid or duplicate module: " + name)
        seen.add(name)
        item = union.get(name, {})
        if item.get("origin") != "vendor_boot" or item.get("sha256") != expected:
            raise SystemExit("Union inventory mismatch: " + name)
        if hashlib.sha256((a.stock_dir / name).read_bytes()).hexdigest() != expected:
            raise SystemExit("Stock file mismatch: " + name)
        entries.append({"path": item.get("archive_path", "lib/modules/" + name),
                        "sha256": expected})
    if not entries:
        raise SystemExit("Empty inventory")
    with a.output.open("x") as stream:
        json.dump({"device": {"codename": "NX809J"}, "entries": entries}, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
