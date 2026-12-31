#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize the scoped AW9620x evidence without upgrading its status."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "validation/aw9620x-nx809j-bits"
SOURCE = ROOT / "variants/nx809j-aw9620x-port/aw9620x.c"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    read = lambda name: json.loads((EVIDENCE / name).read_text())
    build, runtime, functions = (read(n) for n in ("build-comparison.json", "runtime.json", "functions.json"))
    candidate, stock = build["candidate_sha256"], build["stock_sha256"]
    reports = sorted(EVIDENCE.glob("*-emulation.json"))
    cases = 0
    nvr_cases = 0
    for path in reports:
        data = json.loads(path.read_text())
        if data["candidate_sha256"] != candidate:
            raise SystemExit("Mixed candidate hashes: " + path.name)
        if data.get("stock_sha256", stock) != stock:
            raise SystemExit("Mixed stock hashes: " + path.name)
        if path.name == "nvr-chipid-emulation.json":
            nvr_cases = data["compared_cases"]
        else:
            cases += data["compared_cases"]
    flow = read("update-flow-host.json")
    if flow["source_sha256"] != hashlib.sha256(SOURCE.read_bytes()).hexdigest():
        raise SystemExit("Stale source flow test")
    if runtime["candidate_sha256"] != candidate or runtime["stock_sha256"] != stock:
        raise SystemExit("Mixed runtime hashes")
    matching = sum(bool(v["stock"] and v["candidate"]
                        and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"]
                        and v["direct_external_branches_match"]) for v in functions.values())
    report = {"state": "partial_diagnostic", "stock_sha256": stock,
              "candidate_sha256": candidate, "import_versions_match": build["import_crcs_equal"],
              "kernel_source_imports": build["candidate_imports"],
              "normalized_runtime_match": runtime["object_normalized_match"],
              "matching_raw_functions": matching, "function_count": len(functions),
              "stock_only_functions": [n for n, v in functions.items() if v["stock"] and not v["candidate"]],
              "candidate_only_functions": [n for n, v in functions.items() if v["candidate"] and not v["stock"]],
              "repeat_build_bytes_equal": build["full_bytes_equal"], "emulation_cases": cases,
              "candidate_nvr_cases": nvr_cases,
              "host_flow_cases": flow["cases"], "device_test": False, "signed": False,
              "evidence": "validation/aw9620x-nx809j-bits/",
              "scope": "Partial source candidate. Scoped tests and matching imports do not establish full equivalence."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
