#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Preserve source CRCs while recording the stock module owners for FastRPC."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

PROVIDERS = {
    "qcom-scm": (
        "0ce277e1903c855b49d274e0dc305628d6bdf817f8687c91db44bf699cb49d94",
        ("qcom_scm_assign_mem", "qcom_scm_is_available"),
    ),
    "pdr_interface": (
        "5f99634ce7e61613a87de622ead65ccc10bbcf705b0314b02e61a77015828af7",
        ("pdr_add_lookup", "pdr_handle_alloc", "pdr_handle_release"),
    ),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "stock-dir", "output", "report"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    rows = {}
    for line in args.source.read_text().splitlines():
        row = line.split("\t")
        if len(row) != 5 or row[1] in rows:
            raise SystemExit("Invalid source symbol table")
        rows[row[1]] = row
    assignments = {}
    for owner, (digest, names) in PROVIDERS.items():
        module = args.stock_dir / (owner + ".ko")
        if sha(module) != digest:
            raise SystemExit("Unexpected stock provider: " + owner)
        output = subprocess.check_output(["modprobe", "--show-exports", str(module)], text=True)
        exports = {name: crc.lower() for crc, name in (line.split() for line in output.splitlines())}
        for name in names:
            row = rows.get(name)
            if not row or row[0].lower() != exports.get(name) or row[2] not in ("vmlinux", owner):
                raise SystemExit("Source CRC or owner differs: " + name)
            assignments[name] = {"crc": row[0], "previous_owner": row[2], "owner": owner}
            row[2] = owner
    args.output.write_text("".join("\t".join(rows[n]) + "\n" for n in sorted(rows)))
    report = {"source_sha256": sha(args.source), "output_sha256": sha(args.output),
              "assignments": assignments, "scope": "Ownership only. Source CRCs are unchanged."}
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
