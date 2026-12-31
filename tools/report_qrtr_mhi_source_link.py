#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify QRTR MHI against the stock module with source-built providers."""
import argparse
from collections import Counter
import hashlib
import json
import subprocess
from pathlib import Path

from compare_ledtrig_functions import inspect as functions
from compare_module_kcfi import inspect as kcfi
from compare_module_versions import compare, versions
from compare_symbol_order_runtime import compare as runtime


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "sources", "emulation", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = functions(a.stock), functions(a.candidate)
    if len(old) != 9 or old != new:
        raise SystemExit("QRTR MHI function mismatch")
    x, y = kcfi(a.stock), kcfi(a.candidate)
    if x != y:
        raise SystemExit("QRTR MHI KCFI mismatch")
    ver = {k: compare(versions(a.stock, flag), versions(a.candidate, flag))
           for k, flag in (("imports", "--show-modversions"), ("exports", "--show-exports"))}
    for name, count in (("imports", 25), ("exports", 0)):
        row = ver[name]
        if row["stock_count"] != count or any(row[k] for k in ("stock_only", "candidate_only", "crc_differences")):
            raise SystemExit("QRTR MHI version mismatch: " + name)
    owners = Counter(r["owner"] for r in json.loads(a.sources.read_text())["symbols"].values())
    if owners != {"vmlinux": 17, "mhi": 5, "qrtr": 3}:
        raise SystemExit("Unexpected QRTR MHI providers")
    emu = json.loads(a.emulation.read_text())
    if not emu["match"] or emu["case_count"] != 13 or emu["candidate_sha256"] != sha(a.candidate):
        raise SystemExit("QRTR MHI emulation mismatch")
    metadata = {}
    for field in ("name", "license", "vermagic", "depends"):
        values = [subprocess.check_output(["modinfo", "-F", field, str(path)], text=True).strip()
                  for path in (a.stock, a.candidate)]
        if values[0] != values[1]:
            raise SystemExit("QRTR MHI metadata mismatch: " + field)
        metadata[field] = values[0]
    sections = runtime(a.stock, a.candidate)
    if not sections["match"]:
        raise SystemExit("QRTR MHI runtime mismatch: " + str(
            [k for k, v in sections["content_sections"].items() if not v] +
            [k for k, v in sections["relocation_sections"].items() if not v]))
    a.output.mkdir()
    for name, data in (("versions", ver), ("runtime", sections)):
        (a.output / (name + ".json")).write_text(json.dumps(data, indent=2) + "\n")
    report = dict(state="offline_source_linked_match", stock_sha256=sha(a.stock),
                  candidate_sha256=sha(a.candidate), function_count=9, matching_function_bytes=9,
                  kcfi_prefixes=len(x), import_versions=25, export_versions=0,
                  normalized_runtime_match=True, source_provider_counts=dict(owners), metadata=metadata,
                  emulated_cases=13, provider_limitations=[
                      "QRTR provider is the stock-trace diagnostic, unsafe to unload.",
                      "The original QRTR MHI retry path may lose a concurrent completion."],
                  device_installation=False, hardware_test=False, signed=False)
    (a.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
