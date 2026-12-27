#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Reconstruct module dependency ownership from stock metadata and symbol names."""
import argparse
from pathlib import Path
import subprocess

p = argparse.ArgumentParser(description=__doc__)
for arg in ("symbols", "stock", "output"):
    p.add_argument("--" + arg, type=Path, required=True)
a = p.parse_args()


def run(*args):
    return subprocess.check_output(args, text=True).strip()


deps = set(run("modinfo", "-F", "depends", str(a.stock)).split(","))
if deps != {"qcom_ipc_logging", "smem"}:
    raise SystemExit("Unexpected stock dependencies")
imports = {name: crc for crc, name in
           (line.split() for line in run("modprobe", "--show-modversions", str(a.stock)).splitlines())}
# Ownership is inferred from API names and stock dependency metadata.
owners = {"ipc_log_context_create": "qcom_ipc_logging", "ipc_log_string": "qcom_ipc_logging",
          "qcom_smem_alloc": "smem", "qcom_smem_get": "smem"}
lines = a.symbols.read_text().splitlines(keepends=True)
found = set()
for i, line in enumerate(lines):
    fields = line.split()
    if len(fields) >= 4 and fields[1] in owners:
        name = fields[1]
        if name in found or fields[0] != imports.get(name) or fields[2] != "vmlinux":
            raise SystemExit("Symbol mismatch: " + name)
        fields[2] = owners[name]
        lines[i] = "\t".join(fields) + "\t\n"
        found.add(name)
if found != owners.keys():
    raise SystemExit("Missing symbols")
a.output.write_text("".join(lines))
