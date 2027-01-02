#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Derive a boot manifest from the tracked inventory and verified stock union."""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--union", required=True, type=Path)
    parser.add_argument("--stock-dir", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    union = json.loads(args.union.read_text())["modules"]
    with args.inventory.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    entries, seen = [], set()
    for row in rows:
        name, expected = row["file"], row["sha256"]
        if Path(name).name != name or not name.endswith(".ko") or name in seen:
            raise ValueError("Invalid or duplicate module: " + name)
        seen.add(name)
        record = union[name]
        actual = hashlib.sha256((args.stock_dir / name).read_bytes()).hexdigest()
        if record["origin"] != "vendor_boot" or record["sha256"] != expected or actual != expected:
            raise ValueError("Stock verification failed: " + name)
        entries.append({"path": record["archive_path"], "sha256": expected})
    if not entries:
        raise ValueError("Empty inventory")
    result = {"device": {"codename": "NX809J"}, "entries": entries,
              "basis": "Verified union and tracked vendor_boot_only inventory"}
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
