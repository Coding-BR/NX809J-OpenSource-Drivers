#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Validate an offline QRTR trace build and write comparison evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "ipc", "ipc-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repeat", type=Path)
    a = parser.parse_args()
    ipc = json.loads(a.ipc_report.read_text())
    if (ipc["candidate_sha256"] != sha(a.ipc) or not ipc["normalized_runtime_match"]
            or ipc["matching_function_bytes"] != ipc["function_count"]
            or ipc["provider_counts"].get("source_built_module_export") != 2):
        raise SystemExit("IPC source build is not verified")
    if a.repeat and sha(a.repeat) != sha(a.candidate):
        raise SystemExit("Repeat build differs")
    a.output.mkdir()
    common = ["--stock", str(a.stock), "--candidate", str(a.candidate)]
    commands = {
        "functions": ["compare_arm64_function_branches.py"],
        "versions": ["compare_module_versions.py"],
        "kcfi": ["compare_module_kcfi.py"],
        "runtime": ["compare_symbol_order_runtime.py"],
    }
    reports = {}
    for name, (tool,) in commands.items():
        extra = (["--anonymous-rodata-map", str(ROOT / "references/nx809j-qrtr-source-review/stock-trace-anonymous-rodata.json")]
                 if name == "runtime" else [])
        result = subprocess.check_output([sys.executable, str(ROOT / "tools" / tool), *common, *extra], text=True)
        (a.output / (name + ".json")).write_text(result)
        reports[name] = json.loads(result)
    f, v, k, r = (reports[name] for name in ("functions", "versions", "kcfi", "runtime"))
    if (f["raw_matches"] != f["stock_functions"] or f["stock_functions"] != 65
            or not r["match"] or k["shared_tag_count"] != 53
            or k["differences"] or k["stock_only"] or k["candidate_only"]):
        raise SystemExit("Code or runtime comparison failed")
    for name, count in (("imports", 145), ("exports", 8)):
        row = v[name]
        if row["stock_count"] != count or any(row[key] for key in
                ("stock_only", "candidate_only", "crc_differences")):
            raise SystemExit("Version comparison failed: " + name)
    report = dict(state="stock_trace_diagnostic_unsafe_to_unload",
                  stock_sha256=sha(a.stock), candidate_sha256=sha(a.candidate),
                  function_bytes={"matching": 65, "total": 65}, imports=145, exports=8,
                  kcfi_prefixes=53, normalized_runtime_match=True,
                  reproducible_builds=2 if a.repeat else 1,
                  ipc_provider_sha256=sha(a.ipc), signed=False,
                  device_installation=False, hardware_test=False)
    (a.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
