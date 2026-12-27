#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Record inferred QCOM SCM symbol ownership for the EUD comparison."""
import argparse
from pathlib import Path
import subprocess

p = argparse.ArgumentParser(description=__doc__)
for arg in ("symbols", "stock", "output"):
    p.add_argument("--" + arg, type=Path, required=True)
a = p.parse_args()
def run(*args):
    return subprocess.check_output(args, text=True).strip()

if run("modinfo", "-F", "depends", str(a.stock)) != "qcom-scm":
    raise SystemExit("Unexpected stock dependencies")
imports = {name: crc for crc, name in
           (line.split() for line in run("modprobe", "--show-modversions", str(a.stock)).splitlines())}
owners = {"qcom_scm_io_readl", "qcom_scm_io_writel"}
lines = a.symbols.read_text().splitlines(keepends=True)
found = set()
for i, line in enumerate(lines):
    fields = line.split()
    if len(fields) >= 4 and fields[1] in owners:
        name = fields[1]
        if name in found or fields[0] != imports.get(name) or fields[2] != "vmlinux":
            raise SystemExit("Symbol mismatch: " + name)
        fields[2] = "qcom-scm"
        lines[i] = "\t".join(fields) + "\t\n"
        found.add(name)
if found != owners:
    raise SystemExit("Missing symbols")
a.output.write_text("".join(lines))
