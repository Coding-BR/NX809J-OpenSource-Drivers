#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Audit two source builds and read-only live module identity."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

from elftools.elf.elffile import ELFFile


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_id_note(path):
    with path.open("rb") as f:
        elf = ELFFile(f)
        section = elf.get_section_by_name(".note.gnu.build-id")
        return section.data() if section else b""


def metadata(path):
    fields = ("name", "vermagic", "depends", "license", "alias", "firmware", "parm", "srcversion")
    return {field: sorted(subprocess.check_output(
        ["modinfo", "-F", field, str(path)], text=True).splitlines()) for field in fields}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "first", "second", "report-first", "report-second", "overlaps"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--adb", required=True)
    a = p.parse_args()
    filename = a.stock.name
    if not re.fullmatch(r"[a-zA-Z0-9_-]+\.ko", filename):
        raise SystemExit("Invalid module filename")
    name = filename[:-3].replace("-", "_")

    def shell(command):
        return subprocess.check_output([a.adb, "shell", command], text=True).strip()

    if shell("getprop ro.product.model") != "NX809J" or shell("getprop sys.boot_completed") != "1":
        raise SystemExit("Expected a fully booted NX809J")
    modules = [line.split() for line in shell("cat /proc/modules").splitlines()]
    row, = (line for line in modules if line[0].replace("-", "_") == name)
    live_note = subprocess.check_output([a.adb, "exec-out", "su", "-c",
        "cat /sys/module/" + name + "/notes/.note.gnu.build-id"])
    live_hash = shell("sha256sum /vendor_dlkm/lib/modules/" + filename).split()[0]
    note = build_id_note(a.stock)
    stock_hash, first_hash, second_hash = map(sha, (a.stock, a.first, a.second))
    reports = [json.loads(path.read_text()) for path in (a.report_first, a.report_second)]
    for report, digest in zip(reports, (first_hash, second_hash)):
        if report["stock_sha256"] != stock_hash or report["candidate_sha256"] != digest:
            raise SystemExit("Report hashes do not match the supplied modules")
    overlaps = json.loads(a.overlaps.read_text())["overlaps"]
    overlap = next((item for item in overlaps if item["path"] == "lib/modules/" + filename), None)
    meta = [metadata(path) for path in (a.stock, a.first, a.second)]
    changed = [field for field in meta[0] if any(m[field] != meta[0][field] for m in meta[1:])]
    users = [] if row[3] == "-" else sorted(row[3].strip(",").split(","))
    result = {
        "module": name, "stock_sha256": stock_hash, "build_sha256": [first_hash, second_hash],
        "identical_builds": first_hash == second_hash, "reports_identical": reports[0] == reports[1],
        "offline": {key: reports[0][key] for key in (
            "function_count", "matching_raw_functions", "kernel_source_imports",
            "matching_export_count", "versions_match", "export_versions_match", "exports_match",
            "dependencies_match", "normalized_runtime_match")},
        "kcfi_count": len(reports[0]["kcfi"]),
        "kcfi_all_match": all(x["match"] for x in reports[0]["kcfi"].values()),
        "metadata_differences": changed,
        "live": {"slot": shell("getprop ro.boot.slot_suffix"), "state": row[4],
                 "stock_file_hash_matches": live_hash == stock_hash,
                 "stock_build_id_matches": bool(note) and live_note == note,
                 "reference_count": int(row[2]), "dependent_modules": users},
        "ramdisk_overlap": None if overlap is None else {
            "same_stock_hash": overlap["sha256"] == stock_hash,
            "explicit_load": bool(overlap["modules_load_lines"]),
            "reachable_via_modules_dep": overlap["reachable_via_modules_dep"]},
        "limitations": ["Read-only device inspection. Runtime behavior and physical hardware remain untested.",
                        "Live dependents increase replacement risk. No signing or installation was performed."]
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
