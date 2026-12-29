#!/usr/bin/env python3
"""Summarize controlled QCACLD3 QMI header profile comparisons."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-baseline", "kernel-relocations", "oneplus-baseline", "oneplus-relocations"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--kernel-differences", type=Path, required=True)
    p.add_argument("--oneplus-differences", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    profiles = {}
    for name in ("kernel", "oneplus"):
        bp, rp = getattr(a, name + "_baseline"), getattr(a, name + "_relocations")
        base, reloc = json.loads(bp.read_text()), json.loads(rp.read_text())
        profiles[name] = {
            "stock_sha256": base["stock_sha256"], "candidate_sha256": base["candidate_sha256"],
            "candidate_build_id": reloc["candidate_build_id"], "stock_build_id": reloc["stock_build_id"],
            "import_crcs": base["imports"],
            "matching_function_names_with_references": reloc["matching_function_names_with_references"],
            "nonmatching_or_unresolved_names": reloc["nonmatching_or_unresolved_names"],
            "candidate_coverage": reloc["candidate_coverage"],
            "report_sha256": [hashlib.sha256(x.read_bytes()).hexdigest() for x in (bp, rp)]}
    k, o = profiles["kernel"], profiles["oneplus"]
    if k["stock_sha256"] != o["stock_sha256"] or k["stock_build_id"] != o["stock_build_id"]:
        raise ValueError("Profiles use different original modules")
    report = {"profiles": profiles,
              "matching_names_delta": o["matching_function_names_with_references"] -
                                      k["matching_function_names_with_references"],
              "scope": "Static direct relocation comparison. Unknown targets and transitive behavior remain unresolved.",
              "limitations": ["Same source checkout, build path and symbol table were used.",
                              "No device load, hardware test or firmware equivalence was assessed."]}
    kernel_diff = set(json.loads(a.kernel_differences.read_text()))
    oneplus_diff = set(json.loads(a.oneplus_differences.read_text()))
    report["newly_matching_names"] = sorted(kernel_diff - oneplus_diff)
    report["newly_differing_names"] = sorted(oneplus_diff - kernel_diff)
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
