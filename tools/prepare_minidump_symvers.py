#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Assign the inferred minidump provider after checking original import CRCs."""
import argparse
from pathlib import Path
from audit_offline_candidate import versions, run

p = argparse.ArgumentParser(description=__doc__)
for arg in ("symbols", "stock", "output"):
    p.add_argument("--" + arg, type=Path, required=True)
a = p.parse_args()
if "minidump" not in run("modinfo", "-F", "depends", str(a.stock)).split(","):
    raise SystemExit("Missing minidump dependency")
names = {"msm_minidump_add_region", "msm_minidump_enabled"}
imports = versions(a.stock)
required = names & imports.keys()
if "msm_minidump_add_region" not in required:
    raise SystemExit("Missing expected minidump import")
lines = a.symbols.read_text().splitlines(keepends=True)
found = set()
for i, line in enumerate(lines):
    fields = line.split()
    if len(fields) >= 4 and fields[1] in required:
        name = fields[1]
        if name in found or fields[0] != imports[name] or fields[2] != "vmlinux":
            raise SystemExit("Minidump symbol mismatch: " + name)
        fields[2] = "minidump"
        lines[i] = "\t".join(fields) + "\t\n"
        found.add(name)
if found != required:
    raise SystemExit("Missing minidump symbols")
a.output.write_text("".join(lines))
