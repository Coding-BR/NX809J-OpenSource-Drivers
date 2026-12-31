#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the QRTR SMD source-linked build with the stock module."""
import argparse
import collections
import hashlib
import json
from pathlib import Path

from compare_ledtrig_functions import inspect as functions
from compare_module_kcfi import inspect as kcfi
from compare_module_versions import compare, versions
from compare_symbol_order_runtime import compare as runtime


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "sources", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = functions(a.stock), functions(a.candidate)
    if len(old) != 6 or old != new:
        raise SystemExit("QRTR SMD function comparison failed")
    ver = {kind: compare(versions(a.stock, flag), versions(a.candidate, flag))
           for kind, flag in (("imports", "--show-modversions"), ("exports", "--show-exports"))}
    for kind, count in (("imports", 23), ("exports", 0)):
        row = ver[kind]
        if row["stock_count"] != count or any(row[k] for k in
                ("stock_only", "candidate_only", "crc_differences")):
            raise SystemExit("QRTR SMD version mismatch: " + kind)
    a_kcfi, b_kcfi = kcfi(a.stock), kcfi(a.candidate)
    if a_kcfi != b_kcfi:
        raise SystemExit("QRTR SMD KCFI comparison failed")
    sections = runtime(a.stock, a.candidate)
    if not sections["match"]:
        raise SystemExit("QRTR SMD runtime sections differ")
    sources = json.loads(a.sources.read_text())
    owners = collections.Counter(row["owner"] for row in sources["symbols"].values())
    if owners != {"vmlinux": 18, "qrtr": 4, "qcom_glink": 1}:
        raise SystemExit("Unexpected QRTR SMD source providers")
    a.output.mkdir()
    for label, data in (("versions", ver), ("runtime", sections)):
        (a.output / (label + ".json")).write_text(json.dumps(data, indent=2) + "\n")
    report = dict(state="offline_source_linked_diagnostic", stock_sha256=digest(a.stock),
                  candidate_sha256=digest(a.candidate), function_count=6,
                  matching_function_bytes=6, import_versions=23, export_versions=0,
                  normalized_runtime_match=True, kcfi_prefixes=len(a_kcfi),
                  provider_counts={"source_built_kernel": 18, "source_built_module_export": 5},
                  provider_limitations=["QRTR uses an unsafe stock-trace diagnostic.",
                                        "GLINK has a deliberate bounds-check change."],
                  device_installation=False, hardware_test=False, signed=False)
    (a.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
