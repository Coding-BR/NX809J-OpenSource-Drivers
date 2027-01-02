#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize two offline Goodix source-object builds against the ZTE stock module."""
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
    first, second = (a.builds / run for run in ("first", "second"))
    obj = "zte_fingerprint.o"
    def load(tool):
        return json.loads((first / (tool + ".json")).read_text())
    functions = load("compare_ledtrig_functions")
    common = {n: v for n, v in functions.items() if v["stock"] and v["candidate"]}
    def matching(field):
        return [n for n, v in common.items() if v["direct_external_branches_match"]
                and v["stock"][field] == v["candidate"][field]]
    raw = matching("raw_sha256")
    normalized = matching("normalized_internal_calls_sha256")
    kcfi = load("compare_fp_goodix_kcfi")
    runtime = load("compare_module_runtime")
    emulation = load("test_fp_goodix_offline")
    print(json.dumps({
        "state": "source_probe_only", "stock_sha256": sha(a.stock),
        "candidate_object_sha256": sha(first / obj),
        "second_object_sha256": sha(second / obj),
        "identical_clean_objects": sha(first / obj) == sha(second / obj),
        "stock_function_names": sum(bool(v["stock"]) for v in functions.values()),
        "candidate_function_names": sum(bool(v["candidate"]) for v in functions.values()),
        "common_function_names": len(common), "raw_and_external_matches": raw,
        "normalized_and_external_matches": normalized,
        "different_raw_bytes": sorted(set(common) - set(raw)),
        "kcfi_tags": len(kcfi["stock"]), "kcfi_match": kcfi["match"],
        "normalized_runtime_match": runtime["object_normalized_match"],
        "selected_emulation": emulation,
        "open_emulation": load("test_zte_fingerprint_open_emulation"),
        "scope": "Relocatable source object only. No module linked, installed or physically tested."
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
