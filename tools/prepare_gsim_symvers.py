#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Remove GSI's own exports from a diagnostic modpost symbol table."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("input", "stock", "output", "report"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    exported = subprocess.check_output(["modprobe", "--show-exports", str(args.stock)], text=True)
    stock = {name: crc for crc, name in (line.split() for line in exported.splitlines())}
    kept, removed = [], 0
    for line in args.input.read_text().splitlines(keepends=True):
        crc, name, *_ = line.split()
        if name in stock:
            if crc != stock[name]:
                raise SystemExit("Conflicting CRC for " + name)
            removed += 1
        else:
            kept.append(line)
    if len(stock) != 81 or not removed:
        raise SystemExit("Unexpected GSI export table")
    with args.output.open("x") as out:
        out.writelines(kept)
    report = dict(input_sha256=sha(args.input), stock_sha256=sha(args.stock),
                  output_sha256=sha(args.output), stock_exports=len(stock), removed_duplicates=removed,
                  scope="Diagnostic modpost input. Removed matching self-exports only.")
    args.report.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
