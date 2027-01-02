#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize the offline ramdisk build, including failed strict comparisons."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def versions(path, flag):
    lines = subprocess.check_output(["modprobe", flag, str(path)], text=True)
    return {name: crc for crc, name in (line.split()[:2] for line in lines.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "build", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    candidate = a.build / "module/zte_ramdisk_reboot.ko"
    functions = json.loads((a.build / "functions.json").read_text())
    layout = json.loads((a.build / "layout.json").read_text())
    runtime = json.loads((a.build / "runtime.json").read_text())
    providers = json.loads((a.build / "providers.json").read_text())
    stock_exports = versions(a.stock, "--show-exports")
    candidate_exports = versions(candidate, "--show-exports")
    metadata = {}
    for field in ("name", "depends", "vermagic", "license", "alias"):
        values = [subprocess.check_output(["modinfo", "-F", field, str(path)], text=True).strip()
                  for path in (a.stock, candidate)]
        metadata[field] = {"stock": values[0], "candidate": values[1], "match": values[0] == values[1]}
    raw = sum(bool(x["stock"] and x["candidate"] and
                   x["stock"]["raw_sha256"] == x["candidate"]["raw_sha256"] and
                   x["direct_external_branches_match"]) for x in functions.values())
    report = {
        "state": "partial_diagnostic", "accepted": False, "device_test": False,
        "scope": "Offline comparisons only. No kernel acceptance or device testing.",
        "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(candidate.read_bytes()).hexdigest(),
        "stock_exports": stock_exports, "candidate_exports": candidate_exports,
        "export_versions_match": stock_exports == candidate_exports,
        "import_versions_match": versions(a.stock, "--show-modversions") ==
                                 versions(candidate, "--show-modversions"),
        "source_built_imports": providers["counts"].get("source_built_kernel", 0),
        "matching_raw_functions": raw, "function_count": len(functions),
        "layout_match": layout["layout_match"], "normalized_runtime_match": runtime["object_normalized_match"],
        "metadata": metadata,
    }
    if report["stock_sha256"] != layout["stock_sha256"] or report["candidate_sha256"] != layout["candidate_sha256"]:
        raise SystemExit("Layout artifact mismatch")
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
