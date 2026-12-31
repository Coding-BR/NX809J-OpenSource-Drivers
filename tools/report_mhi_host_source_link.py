#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the source-linked MHI build with the original module."""
import argparse
from collections import Counter
import hashlib
import json
import subprocess
from pathlib import Path

from compare_ledtrig_functions import inspect as functions
from compare_module_kcfi import inspect as kcfi
from compare_module_versions import compare, versions
from compare_mhi_runtime import compare_mhi as runtime


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "sources", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = functions(a.stock), functions(a.candidate)
    if len(old) != 215 or old != new:
        raise SystemExit("MHI function comparison failed")
    old_kcfi, new_kcfi = kcfi(a.stock), kcfi(a.candidate)
    if len(old_kcfi) != 201 or old_kcfi != new_kcfi:
        raise SystemExit("MHI KCFI comparison failed")
    ver = {k: compare(versions(a.stock, flag), versions(a.candidate, flag))
           for k, flag in (("imports", "--show-modversions"), ("exports", "--show-exports"))}
    for name, count in (("imports", 134), ("exports", 63)):
        row = ver[name]
        if row["stock_count"] != count or any(row[k] for k in ("stock_only", "candidate_only", "crc_differences")):
            raise SystemExit("MHI version comparison failed: " + name)
    source = json.loads(a.sources.read_text())
    owners = Counter(r["owner"] for r in source["symbols"].values())
    if owners != {"vmlinux": 129, "pci-msm-drv": 2, "qcom_ipc_logging": 3}:
        raise SystemExit("Unexpected MHI source providers")
    metadata = {}
    for field in ("name", "license", "vermagic", "depends"):
        values = [subprocess.check_output(["modinfo", "-F", field, str(path)], text=True).strip()
                  for path in (a.stock, a.candidate)]
        if values[0] != values[1]:
            raise SystemExit("MHI metadata mismatch: " + field)
        metadata[field] = values[0]
    sections = runtime(a.stock, a.candidate)
    if not sections["match"]:
        raise SystemExit("MHI normalized runtime mismatch")
    a.output.mkdir()
    for name, data in (("versions", ver), ("runtime", sections)):
        (a.output / (name + ".json")).write_text(json.dumps(data, indent=2) + "\n")
    report = dict(state="offline_source_linked_match", stock_sha256=sha(a.stock),
                  candidate_sha256=sha(a.candidate), function_count=215, matching_function_bytes=215,
                  kcfi_prefixes=201, import_versions=134, export_versions=63,
                  source_provider_counts=dict(owners), metadata=metadata,
                  runtime_record_comparisons=sections["record_comparisons"],
                  normalized_runtime_match=sections["match"],
                  differing_content_sections=[k for k, v in sections["content_sections"].items() if not v],
                  differing_relocation_sections=[k for k, v in sections["relocation_sections"].items() if not v],
                  device_installation=False, hardware_test=False, signed=False)
    (a.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
