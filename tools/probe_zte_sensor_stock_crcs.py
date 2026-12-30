#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the pinned sensor sources and generate import versions from Kbuild objects."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "references/nx809j-zte-sensor-sensitivity-stock-review"
STOCK_SHA = "1f1340bea19dddf3aa5d5b48028c47611f8a222f025b43dde883950573c64032"
UPSTREAM_SHA = "f3fa3b23942dd462c2dcfe328ec9f915621f576e2ae03dff59a93831ae63ddf3"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kernel-source", type=Path, required=True)
    parser.add_argument("--kernel-out", type=Path)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if sha(args.stock) != STOCK_SHA or sha(REFERENCE / "upstream-sensors_sensitivity.c") != UPSTREAM_SHA:
        raise ValueError("Unexpected stock or upstream source")
    for entry in json.loads((REFERENCE / "sources.json").read_text()):
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise ValueError("Source mismatch: " + entry["path"])
    manifest = json.loads((REFERENCE / "kernel-providers.json").read_text())
    provenance = {(e["kernel_path"], e["sha256"]): e for e in json.loads(
        (REFERENCE / "kernel-source-provenance.json").read_text())}
    for entry in manifest:
        if (entry["kernel_path"], entry["sha256"]) not in provenance:
            raise ValueError("Missing kernel source provenance: " + entry["kernel_path"])
        if sha(args.kernel_source / entry["kernel_path"]) != entry["sha256"]:
            raise ValueError("Kernel source mismatch: " + entry["kernel_path"])
    if not args.output:
        print("Pinned inputs verified")
        return
    if not args.kernel_out:
        parser.error("--kernel-out is required with --output")
    lines = subprocess.check_output(["modprobe", "--show-modversions", str(args.stock)], text=True)
    stock = {name: crc for crc, name in (line.split() for line in lines.splitlines())}
    symbols = {}
    for entry in manifest:
        obj = Path(entry["kernel_path"]).with_suffix(".o")
        cmd = args.kernel_out / obj.parent / ("." + obj.name + ".cmd")
        generated = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", cmd.read_text(), re.M))
        for name, crc in entry["symbols"].items():
            if generated.get(name) != crc or stock.get(name) != crc:
                raise ValueError("CRC mismatch: " + name)
            symbols[name] = {"compiled_crc": crc, "source": entry["kernel_path"],
                             "source_sha256": entry["sha256"],
                             "source_url": (provenance[(entry["kernel_path"], entry["sha256"])].get("source_url")
                                            or provenance[(entry["kernel_path"], entry["sha256"])]["upstream_url"]),
                             "kind": "source_built_kernel"}
    if symbols.keys() != stock.keys() or len(symbols) != 19:
        raise ValueError("Incomplete stock import evidence")
    args.output.write_text(json.dumps({"stock_sha256": STOCK_SHA, "import_count": len(symbols),
                                      "symbols": symbols}, indent=2, sort_keys=True) + "\n")
    (args.output.parent / "providers.symvers").write_text("".join(
        f"{symbols[name]['compiled_crc']}\t{name}\tvmlinux\tEXPORT_SYMBOL\t\n"
        for name in sorted(symbols)))
    print("Source CRC matches", len(symbols))


if __name__ == "__main__":
    main()
