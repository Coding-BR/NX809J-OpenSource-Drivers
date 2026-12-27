#!/usr/bin/env python3
"""Audit a local CoreSight dummy trial without loading a module."""
import argparse
import json
import subprocess
from pathlib import Path

from audit_offline_candidate import sha, verify_signature
from compare_ledtrig_functions import inspect


def versions(path):
    result = subprocess.check_output(["modprobe", "--show-modversions", str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in result.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "runtime-result"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--certificate", type=Path)
    a = p.parse_args()
    old, new = versions(a.stock), versions(a.candidate)
    sf, cf = inspect(a.stock), inspect(a.candidate)
    same = sorted(k for k in sf.keys() & cf.keys()
                  if sf[k]["raw_sha256"] == cf[k]["raw_sha256"])
    runtime = json.loads(a.runtime_result.read_text())
    old_sha, new_sha = (sha(f.read_bytes()) for f in (a.stock, a.candidate))
    if runtime["stock_sha256"] != old_sha or runtime["candidate_sha256"] != new_sha:
        raise SystemExit("Comparison hashes do not match the supplied modules")
    if a.certificate:
        verify_signature(a.candidate, a.certificate)
    result = {
        "status": "REVIEW_REQUIRED", "stock_sha256": old_sha,
        "candidate_sha256": new_sha, "stock_imports": len(old),
        "candidate_imports": len(new), "matching_import_crcs": sum(
            old[k] == new[k] for k in old.keys() & new.keys()),
        "candidate_only_imports": {k: new[k] for k in sorted(new.keys() - old.keys())},
        "stock_only_imports": {k: old[k] for k in sorted(old.keys() - new.keys())},
        "different_import_crcs": {k: [old[k], new[k]] for k in sorted(old.keys() & new.keys())
                                  if old[k] != new[k]},
        "matching_function_bytes": len(same), "matching_functions": same,
        "stock_functions": len(sf), "candidate_functions": len(cf),
        "runtime_sections_match": runtime["object_normalized_match"],
        "cms_verified": bool(a.certificate), "device_writes": False,
        "kernel_acceptance_tested": False, "hardware_tested": False,
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
