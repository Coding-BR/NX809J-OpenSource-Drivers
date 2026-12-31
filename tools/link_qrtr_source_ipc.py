#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Replace the two QRTR IPC symbol entries with exports from a verified build."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "ipc", "report", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    report = json.loads(args.report.read_text())
    digest = hashlib.sha256(args.ipc.read_bytes()).hexdigest()
    if not (report["candidate_sha256"] == digest
            and report["normalized_runtime_match"]
            and report["matching_function_bytes"] == report["function_count"] == 31
            and report["import_versions"] == 49 and report["export_versions"] == 20
            and report["provider_counts"].get("source_built_module_export") == 2):
        raise SystemExit("IPC build report does not meet the source comparison requirements")
    output = subprocess.check_output(["modprobe", "--show-exports", str(args.ipc)], text=True)
    exports = {name: crc.lower() for crc, name in (line.split() for line in output.splitlines())}
    lines = json.loads(args.base.read_text())["lines"]
    required = {"ipc_log_context_create", "ipc_log_string"}
    found = set()
    result = []
    for line in lines:
        fields = line.rstrip("\n").split("\t")
        if len(fields) < 4:
            raise SystemExit("Invalid base symbol record")
        crc, name, owner, kind = fields[:4]
        if name in required:
            if owner != "qcom_ipc_logging" or exports.get(name) != crc.lower():
                raise SystemExit("IPC export mismatch: " + name)
            if name in found:
                raise SystemExit("Duplicate IPC export: " + name)
            fields[0] = exports[name]
            found.add(name)
        result.append("\t".join(fields) + "\n")
    if found != required:
        raise SystemExit("Missing IPC exports in base")
    args.output.write_text("".join(result))


if __name__ == "__main__":
    main()
