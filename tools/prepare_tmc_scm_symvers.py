#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Assign the inferred SCM dependency for the TMC comparison."""
import argparse
from pathlib import Path
import subprocess

p = argparse.ArgumentParser(description=__doc__)
for arg in ("symbols", "stock", "output"):
    p.add_argument("--" + arg, type=Path, required=True)
a = p.parse_args()
def run(*args):
    return subprocess.check_output(args, text=True).strip()
if "qcom-scm" not in run("modinfo", "-F", "depends", str(a.stock)).split(","):
    raise SystemExit("Unexpected dependencies")
imports = {name: crc for crc, name in
           (line.split() for line in run("modprobe", "--show-modversions", str(a.stock)).splitlines())}
lines = a.symbols.read_text().splitlines(keepends=True)
found = False
for i, line in enumerate(lines):
    f = line.split()
    if len(f) >= 4 and f[1] == "qcom_scm_assign_mem":
        if found or f[0] != imports.get(f[1]) or f[2] != "vmlinux":
            raise SystemExit("SCM symbol mismatch")
        f[2] = "qcom-scm"
        lines[i] = "\t".join(f) + "\t\n"
        found = True
if not found:
    raise SystemExit("SCM symbol missing")
a.output.write_text("".join(lines))
