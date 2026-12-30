#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Locate source leads for DWC3 MSM imports without loading any module."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "references/nx809j-dwc3-msm-source-probe/build-inputs.json"
EXPORT = re.compile(rb"\bEXPORT_SYMBOL(?:_GPL|_NS|_NS_GPL|_GPL_FUTURE)?\s*\(\s*([A-Za-z_]\w*)")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    p = subprocess.run(["modprobe", option, str(path)], text=True, capture_output=True)
    if p.returncode and not (not p.stdout and "No data available" in p.stderr):
        raise RuntimeError(p.stderr)
    return {name: crc for crc, name in (line.split() for line in p.stdout.splitlines())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "provider-directory", "kernel-source", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    if sha(args.stock) != json.loads(INPUTS.read_text())["stock_sha256"]:
        raise SystemExit("Unexpected stock module")
    imports = versions(args.stock, "--show-modversions")
    dependencies = subprocess.check_output(
        ["modinfo", "-F", "depends", str(args.stock)], text=True).strip().split(",")
    providers = {}
    for name in dependencies:
        path = args.provider_directory / (name + ".ko")
        if not path.exists():
            raise SystemExit("Missing stock provider: " + name)
        providers[name] = (sha(path), versions(path, "--show-exports"))

    # Previous source builds provide leads with a recorded expected CRC.
    prior = {}
    for manifest in sorted((ROOT / "references").glob("nx809j-*-source-abi/kernel-providers.json")):
        for entry in json.loads(manifest.read_text()):
            path = args.kernel_source / entry["kernel_path"]
            if not path.is_file() or sha(path) != entry["sha256"]:
                continue
            for symbol, crc in entry["symbols"].items():
                prior.setdefault((symbol, crc), set()).add(entry["kernel_path"])

    records = {}
    pending = set()
    for symbol, crc in sorted(imports.items()):
        owners = [name for name, (_, exports) in providers.items() if exports.get(symbol) == crc]
        paths = sorted(prior.get((symbol, crc), set()))
        records[symbol] = {"stock_crc": crc, "stock_provider_matches": owners,
                           "prior_kernel_source_paths": paths, "literal_kernel_exports": []}
        if not owners and not paths:
            pending.add(symbol)

    # Literal exports are source leads. Conditional compilation and CRCs need a build.
    visited = set()
    for directory, dirs, files in os.walk(args.kernel_source.resolve(), followlinks=True):
        stat = os.stat(directory)
        identity = (stat.st_dev, stat.st_ino)
        if identity in visited:
            dirs[:] = []
            continue
        visited.add(identity)
        dirs[:] = sorted(d for d in dirs if d not in
                         {".git", "Documentation", "tools", "samples", "out", "build"})
        for filename in sorted(files):
            if not filename.endswith((".c", ".h", ".S")):
                continue
            path = Path(directory) / filename
            try:
                data = path.read_bytes()
            except OSError:
                continue
            hits = {m.decode() for m in EXPORT.findall(data)} & pending
            if not hits:
                continue
            relative = str(path.relative_to(args.kernel_source.resolve()))
            digest = hashlib.sha256(data).hexdigest()
            for symbol in hits:
                records[symbol]["literal_kernel_exports"].append(
                    {"path": relative, "sha256": digest})

    counts = {
        "stock_imports": len(imports),
        "matching_stock_provider_exports": sum(bool(r["stock_provider_matches"]) for r in records.values()),
        "prior_kernel_source_leads": sum(bool(r["prior_kernel_source_paths"]) for r in records.values()),
        "literal_kernel_source_leads": sum(bool(r["literal_kernel_exports"]) for r in records.values()),
        "unresolved": sum(not (r["stock_provider_matches"] or r["prior_kernel_source_paths"]
                               or r["literal_kernel_exports"]) for r in records.values()),
    }
    report = {"stock_sha256": sha(args.stock), "counts": counts, "imports": records,
              "stock_providers": {name: digest for name, (digest, _) in providers.items()},
              "scope": "Source leads and stock export CRCs only. No new source-generated CRCs or module build."}
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
