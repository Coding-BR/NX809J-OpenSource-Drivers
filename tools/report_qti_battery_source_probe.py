#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize source-object comparisons without treating them as a complete module."""
import argparse
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--builds", type=Path, required=True)
    p.add_argument("--stock", type=Path, required=True)
    a = p.parse_args()
    result = {}
    for name in ("qti_battery_charger", "zte_callbacks", "zte_battery_set_prop"):
        first, second = (a.builds / run / (name + ".o") for run in ("first", "second"))
        functions = json.loads((a.builds / "first" / (name + ".json")).read_text())
        common = {n: v for n, v in functions.items() if v["stock"] and v["candidate"]}
        raw = [n for n, v in common.items()
               if v["direct_external_branches_match"] and
               v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"]]
        normalized = [n for n, v in common.items()
                      if v["direct_external_branches_match"] and
                      v["stock"]["normalized_internal_calls_sha256"] ==
                      v["candidate"]["normalized_internal_calls_sha256"]]
        result[name] = {
            "object_sha256": sha(first), "second_object_sha256": sha(second),
            "identical_clean_objects": sha(first) == sha(second),
            "stock_named_functions": sum(bool(v["stock"]) for v in functions.values()),
            "candidate_named_functions": sum(bool(v["candidate"]) for v in functions.values()),
            "common_named_functions": len(common), "raw_and_external_matches": raw,
            "normalized_and_external_matches": normalized,
        }
    print(json.dumps({"state": "source_probe_only", "stock_sha256": sha(a.stock),
                      "candidate_object_sha256": result["qti_battery_charger"]["object_sha256"],
                      "objects": result,
                      "scope": "Separate source objects only. No linked module, ABI proof, hardware test or installation."},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
