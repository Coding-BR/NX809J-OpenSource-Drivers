#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Audit two offline q6_pdr_dlkm builds; never access a device."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
STOCK = "4eb88984f7b1c3a3c2fa8692891caf77241ce8c36e1e543efe3b6eb38e350cd9"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    result = subprocess.run(["modprobe", option, str(path)], capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr)
    return {name: crc for crc, name in (line.split() for line in result.stdout.splitlines())}


def field(path, name):
    return sorted(subprocess.check_output(["modinfo", "-F", name, str(path)], text=True).splitlines())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "first", "second"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    if sha(args.stock) != STOCK:
        raise SystemExit("Unexpected original module")
    reports = []
    for directory in (args.first, args.second):
        report = json.loads((directory / "report.json").read_text())
        candidate = directory / "module/q6_pdr_dlkm.ko"
        if (report["stock_sha256"] != STOCK or report["candidate_sha256"] != sha(candidate)
                or report["matching_raw_functions"] != report["function_count"]
                or report["function_count"] != 4 or not report["normalized_runtime_match"]
                or not report["export_versions_match"] or not report["dependencies_match"]
                or report["provider_counts"] != {"source_built_kernel": 2, "source_built_module_export": 3}
                or report["module_provider_states"] != {"pdr_interface": "partial_diagnostic"}
                or not all(v["match"] for v in report["kcfi"].values())
                or len(report["kcfi"]) != 2):
            raise SystemExit("Incomplete source-linked comparison")
        for option in ("--show-modversions", "--show-exports"):
            if versions(args.stock, option) != versions(candidate, option):
                raise SystemExit("Version mismatch: " + option)
        for name in ("vermagic", "license", "depends", "alias", "firmware", "parm", "softdep"):
            if field(args.stock, name) != field(candidate, name):
                raise SystemExit("Metadata mismatch: " + name)
        reports.append(report)
    if reports[0]["candidate_sha256"] != reports[1]["candidate_sha256"]:
        raise SystemExit("Independent ELF builds differ")
    # Compare function and normalized runtime reports independently of ELF build paths.
    for name in ("functions.json", "runtime.json", "kcfi.json"):
        a = json.loads((args.first / name).read_text())
        b = json.loads((args.second / name).read_text())
        if name == "runtime.json":
            a.pop("candidate_sha256", None)
            b.pop("candidate_sha256", None)
        if a != b:
            raise SystemExit("Repeated comparison differs: " + name)
    result = {
        "state": "offline_match_with_partial_provider",
        "stock_sha256": STOCK,
        "candidate_sha256": [r["candidate_sha256"] for r in reports],
        "identical_elf": reports[0]["candidate_sha256"] == reports[1]["candidate_sha256"],
        "matching_raw_functions": 4, "function_count": 4,
        "normalized_runtime_match": True, "export_versions_match": True,
        "import_versions_match": True, "kcfi_exports_match": 2,
        "provider_counts": reports[0]["provider_counts"],
        "module_provider_states": reports[0]["module_provider_states"],
        "metadata_fields_checked": ["vermagic", "license", "depends", "alias", "firmware", "parm", "softdep"],
        "device_test": False,
        "limitations": ["Remoteproc in the PDR provider chain remains partial.",
                        "Physical audio-domain recovery and complete behavioral equivalence are unverified."],
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
