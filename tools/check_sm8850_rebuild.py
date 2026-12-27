#!/usr/bin/env python3
"""Require exact runtime, symbol and dependency matches against NX809J originals."""
import argparse
import hashlib
import json
from pathlib import Path

from audit_offline_candidate import build_id, exports, run, versions
from compare_export_classes import inspect as export_classes
from compare_ledtrig_functions import inspect as functions

REF = Path(__file__).resolve().parents[1] / "references/oneplus-sm8850-recovery/device-reference.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def metadata(path):
    keys = ("name", "description", "alias", "depends", "softdep", "license", "import_ns", "parm")
    return {key: sorted(run("modinfo", "-F", key, str(path)).splitlines()) for key in keys}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "runtime"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    old, new = args.stock, args.candidate
    runtime = json.loads(args.runtime.read_text())
    device = json.loads(REF.read_text())
    source = digest(old)
    candidate = digest(new)
    reference = next(v for v in device["modules"].values() if v["installed_sha256"] == source)
    stock_meta, candidate_meta = metadata(old), metadata(new)
    old_magic, new_magic = [run("modinfo", "-F", "vermagic", str(p)) for p in (old, new)]
    old_funcs, new_funcs = functions(old), functions(new)
    old_versions, new_versions = versions(old), versions(new)
    checks = {
        "running_reference_build_id": build_id(old) == reference["running_build_id"],
        "runtime_report_hashes": (source, candidate) == (runtime["stock_sha256"], runtime["candidate_sha256"]),
        "runtime_bytes_and_relocations": runtime["match"] and runtime["object_normalized_match"],
        "function_bytes_and_calls": bool(old_funcs) and old_funcs == new_funcs,
        "import_versions": bool(old_versions) and old_versions == new_versions,
        "exports_and_classes": exports(old) == exports(new) and export_classes(old) == export_classes(new),
        "module_metadata": stock_meta == candidate_meta,
        "providers": sorted(filter(None, ",".join(candidate_meta["depends"]).split(","))) == reference["providers"],
        "release_matches_running_kernel": new_magic.split()[0] == device["kernel"],
        "vermagic_flags": old_magic.split()[1:] == new_magic.split()[1:],
    }
    print(json.dumps({"stock_sha256": source, "candidate_sha256": candidate,
                      "match": all(checks.values()), "checks": checks, "stock_metadata": stock_meta,
                      "candidate_metadata": candidate_meta, "stock_vermagic": old_magic,
                      "candidate_vermagic": new_magic, "release_prefix_equal": old_magic == new_magic,
                      "device_writes": False, "hardware_tested": False}, indent=2))
    if not all(checks.values()):
        raise SystemExit("Unmatched checks: " + ", ".join(k for k, v in checks.items() if not v))


if __name__ == "__main__":
    main()
