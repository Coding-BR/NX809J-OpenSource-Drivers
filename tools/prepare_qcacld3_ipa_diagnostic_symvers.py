#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Prepare a stock-derived diagnostic import table for the full IPA build."""
import argparse
from pathlib import Path
import subprocess

from assemble_source_module_symvers import module_exports, versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock-dir", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    stock = a.stock_dir / "ipam.ko"
    wanted = versions(stock, "--show-modversions")
    deps = subprocess.check_output(["modinfo", "-F", "depends", str(stock)], text=True).strip().split(",")
    owners = {}
    for dep in deps:
        for name, crc, kind, ns in module_exports(a.stock_dir / (dep + ".ko")):
            if name not in wanted:
                continue
            if name in owners:
                raise SystemExit("Duplicate provider: " + name)
            owners[name] = (dep, crc, kind, ns)
    with a.output.open("x") as out:
        for name, crc in sorted(wanted.items()):
            # Kernel export classes are placeholders in this diagnostic table.
            dep, actual, kind, ns = owners.get(name, ("vmlinux", crc, "EXPORT_SYMBOL_GPL", ""))
            if actual != crc:
                raise SystemExit("Stock provider CRC mismatch: " + name)
            out.write("\t".join((crc, name, dep, kind, ns)) + "\n")


if __name__ == "__main__":
    main()
