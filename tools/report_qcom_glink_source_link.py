#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the scoped GLINK candidate and its QRTR wakeup export."""
import argparse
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
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    old, new = functions(a.stock), functions(a.candidate)
    changed = sorted(n for n in old.keys() | new.keys()
                     if not old.get(n) or not new.get(n)
                     or old[n]["raw_sha256"] != new[n]["raw_sha256"])
    if len(old) != 50 or len(new) != 50 or changed != ["qcom_glink_prepare_da_for_cpu"]:
        raise SystemExit("Unexpected GLINK function differences")
    name = "qcom_glink_is_wakeup"
    if old[name] != new[name]:
        raise SystemExit("Wakeup function differs")
    ver = {kind: compare(versions(a.stock, flag), versions(a.candidate, flag))
           for kind, flag in (("imports", "--show-modversions"), ("exports", "--show-exports"))}
    for kind, count in (("imports", 81), ("exports", 16)):
        row = ver[kind]
        if row["stock_count"] != count or any(row[k] for k in
                ("stock_only", "candidate_only", "crc_differences")):
            raise SystemExit("GLINK version mismatch: " + kind)
    a_kcfi, b_kcfi = kcfi(a.stock), kcfi(a.candidate)
    if a_kcfi.get(name) != b_kcfi.get(name) or name not in a_kcfi:
        raise SystemExit("Wakeup KCFI prefix differs")
    sections = runtime(a.stock, a.candidate)
    a.output.mkdir()
    for label, data in (("versions", ver), ("runtime", sections)):
        (a.output / (label + ".json")).write_text(json.dumps(data, indent=2) + "\n")
    report = dict(state="offline_scoped_review", stock_sha256=digest(a.stock),
                  candidate_sha256=digest(a.candidate), function_count=50,
                  matching_function_bytes=49, import_versions=81, export_versions=16,
                  normalized_runtime_match=sections["match"],
                  changed_functions=changed,
                  verified_exports={name: {"crc": versions(a.candidate, "--show-exports")[name],
                                           "function_sha256": new[name]["raw_sha256"],
                                           "kcfi": b_kcfi[name]}},
                  device_installation=False, hardware_test=False, signed=False)
    (a.output / "report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
