#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare offline KGSL imports against kernel and supplied module exports.

Supplied modules must have separately documented source provenance. Matching
CRCs establish interface metadata only, not implementation equivalence.
"""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(*args):
    return subprocess.check_output(args, text=True)


def versions(path, flag):
    return {name: crc.lower() for crc, name in
            (line.split() for line in run("modprobe", flag, str(path)).splitlines())}


def object_exports(path, build):
    """Read export kinds and generated CRCs using the prepared kernel modpost."""
    path = path.resolve()
    with tempfile.TemporaryDirectory(prefix="nx809j-exports-") as temp:
        directory = Path(temp)
        (directory / "vmlinux.o").symlink_to(path)
        (directory / ".vmlinux.objs").write_text(str(path) + "\n")
        subprocess.run([str(build / "scripts/mod/modpost"), "-M", "-m", "-o",
                        "Module.symvers", "vmlinux.o"], cwd=directory, check=True,
                       stdout=subprocess.DEVNULL)
        result = {}
        for line in (directory / "Module.symvers").read_text().splitlines():
            crc, name, _, kind, namespace = line.split("\t")
            result[name] = crc.lower()
        return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("candidate", "stock", "kernel-report", "output"):
        p.add_argument("--" + arg, type=Path, required=True)
    p.add_argument("--provider", type=Path, action="append", default=[])
    p.add_argument("--object-provider", type=Path, action="append", default=[])
    p.add_argument("--kernel-build", type=Path)
    a = p.parse_args()
    if a.object_provider and not a.kernel_build:
        p.error("--object-provider requires --kernel-build")
    kernel = json.loads(a.kernel_report.read_text())
    if kernel["candidate_sha256"] != digest(a.candidate) or kernel["stock_sha256"] != digest(a.stock):
        raise SystemExit("Kernel report does not describe these inputs")
    expected = versions(a.stock, "--show-modversions")
    providers = {}
    for path in a.provider:
        name = run("modinfo", "-F", "name", str(path)).strip()
        if name in providers:
            raise SystemExit("Duplicate provider: " + name)
        providers[name] = {"sha256": digest(path), "exports": versions(path, "--show-exports"),
                           "matching_imports": [], "type": "module"}
    for path in a.object_provider:
        name = "object:" + path.stem
        if name in providers:
            raise SystemExit("Duplicate provider: " + name)
        providers[name] = {"sha256": digest(path), "exports": object_exports(path, a.kernel_build),
                           "matching_imports": [], "type": "object"}
    rows = {}
    for name, entry in kernel["symbols"].items():
        crc = expected.get(name)
        if crc != entry["stock_crc"]:
            raise SystemExit("Inconsistent stock version: " + name)
        matches = [n for n, provider in providers.items() if crc and provider["exports"].get(name) == crc]
        if entry["status"] == "match":
            rows[name] = {"status": "kernel_source_match", "crc": crc}
        elif len(matches) == 1:
            owner = matches[0]
            providers[owner]["matching_imports"].append(name)
            status = ("object_export_match" if providers[owner]["type"] == "object"
                      else "module_export_match")
            rows[name] = {"status": status, "crc": crc, "provider": owner}
        else:
            status = "no_stock_version" if crc is None else "unresolved"
            rows[name] = {"status": status, "crc": crc, "kernel_status": entry["status"],
                          "matching_modules": matches}
    counts = {}
    for row in rows.values():
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    for provider in providers.values():
        del provider["exports"]
        provider["matching_imports"].sort()
    report = {"scope": "Offline CRC coverage only. Supplied module provenance and runtime require separate review.",
              "candidate_sha256": digest(a.candidate), "stock_sha256": digest(a.stock),
              "counts": counts, "providers": providers, "symbols": rows}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
