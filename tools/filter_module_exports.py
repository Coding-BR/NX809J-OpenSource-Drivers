#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Remove a module's own verified exports from a diagnostic symbol table."""
import argparse
from pathlib import Path
import subprocess

p = argparse.ArgumentParser(description=__doc__)
for arg in ("symbols", "module", "output"):
    p.add_argument("--" + arg, type=Path, required=True)
a = p.parse_args()
rows = subprocess.check_output(["modprobe", "--show-exports", str(a.module)], text=True).splitlines()
exports = {name: crc for crc, name in (row.split() for row in rows)}
if not exports:
    raise SystemExit("No module exports")
lines = a.symbols.read_text().splitlines(keepends=True)
found = set()
result = []
for line in lines:
    fields = line.split()
    if len(fields) >= 2 and fields[1] in exports:
        name = fields[1]
        if fields[0] != exports[name] or name in found:
            raise SystemExit("Diagnostic export mismatch: " + name)
        found.add(name)
    else:
        result.append(line)
if found != exports.keys():
    raise SystemExit("Missing diagnostic exports")
a.output.write_text("".join(result))
