#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Assign the verified telemetry export to its actual module for offline modpost."""
import argparse
from pathlib import Path
import subprocess

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--symbols", type=Path, required=True)
p.add_argument("--provider", type=Path, required=True)
p.add_argument("--output", type=Path, required=True)
a = p.parse_args()
rows = subprocess.check_output(["modprobe", "--show-exports", str(a.provider)], text=True).splitlines()
exports = {name: crc for crc, name in (row.split() for row in rows)}
name = "get_telemetry_counter_value"
if a.provider.stem != "cpuss_telemetry" or name not in exports:
    raise SystemExit("Expected cpuss_telemetry provider export")
lines = a.symbols.read_text().splitlines(keepends=True)
found = 0
for i, line in enumerate(lines):
    fields = line.split()
    if len(fields) >= 4 and fields[1] == name:
        if fields[0] != exports[name] or fields[2] != "vmlinux":
            raise SystemExit("Provider CRC or diagnostic owner differs")
        lines[i] = line.replace("\tvmlinux\t", "\tcpuss_telemetry\t")
        found += 1
if found != 1:
    raise SystemExit("Expected exactly one diagnostic telemetry symbol")
a.output.write_text("".join(lines))
