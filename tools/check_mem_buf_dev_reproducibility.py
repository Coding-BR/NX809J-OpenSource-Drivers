#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check two clean mem_buf_dev builds and compare them with the stock module."""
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
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "stock"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    modules = [d / "module/mem_buf_dev.ko" for d in (a.first, a.second)]
    reports = [json.loads((d / "report.json").read_text()) for d in (a.first, a.second)]
    if any(r["stock_sha256"] != sha(a.stock) or r["candidate_sha256"] != sha(m)
           for r, m in zip(reports, modules)):
        raise SystemExit("Build report hash mismatch")
    if modules[0].read_bytes() != modules[1].read_bytes():
        raise SystemExit("Clean builds differ")
    checks = {}
    for tool, flags in (
        ("compare_arm64_function_branches", []),
        ("compare_module_runtime", ["--codetag-lines", "--named-bss", "--named-data"]),
        ("compare_module_metadata", []), ("compare_module_versions", []),
        ("compare_export_classes", []), ("compare_module_kcfi", []),
    ):
        cmd = [sys.executable, str(ROOT / "tools" / (tool + ".py")),
               "--stock", str(a.stock), "--candidate", str(modules[0]), *flags]
        d = json.loads(subprocess.check_output(cmd, text=True))
        if tool == "compare_arm64_function_branches":
            ok = d["raw_matches"] == d["stock_functions"] == d["candidate_functions"] == 116
            checks["raw_functions"] = d["raw_matches"]
        elif tool == "compare_module_metadata":
            ok = all(v["match"] for v in d["metadata"].values())
        elif tool == "compare_module_versions":
            ok = all(not d[k]["crc_differences"] and not d[k]["stock_only"]
                     and not d[k]["candidate_only"] for k in ("imports", "exports"))
            checks["import_crcs"] = d["imports"]["stock_count"]
            checks["export_crcs"] = d["exports"]["stock_count"]
            ok = ok and checks["import_crcs"] == 104 and checks["export_crcs"] == 67
        elif tool == "compare_module_kcfi":
            ok = (not d["differences"] and not d["stock_only"] and not d["candidate_only"]
                  and d["shared_tag_count"] == 104)
            checks["kcfi_prefixes"] = d["shared_tag_count"]
        elif tool == "compare_module_runtime":
            ok = d["object_normalized_match"]
        else:
            ok = d["match"]
        checks[tool] = bool(ok)
    if not all(v for v in checks.values()):
        raise SystemExit("Comparison failed")
    print(json.dumps({"stock_sha256": sha(a.stock), "candidate_sha256": sha(modules[0]),
                      "identical_clean_builds": True, "checks": checks,
                      "provider_counts": reports[0]["provider_counts"],
                      "scope": "Offline comparison. KCFI type IDs are unavailable in the stock file. No device test."},
                     indent=2))


if __name__ == "__main__":
    main()
