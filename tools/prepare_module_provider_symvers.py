#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Assign diagnostic symbols to a verified local module provider."""
import argparse
from pathlib import Path
import subprocess

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--symbols", type=Path, required=True)
p.add_argument("--provider", type=Path, required=True)
p.add_argument("--consumer", type=Path, action="append", required=True)
p.add_argument("--output", type=Path, required=True)
a = p.parse_args()


def table(flag, path):
    result = subprocess.run(["modprobe", flag, str(path)], capture_output=True, text=True)
    if result.returncode:
        raise SystemExit(result.stderr)
    return {name: crc for crc, name in (line.split() for line in result.stdout.splitlines())}


provider = table("--show-exports", a.provider)
used = {}
for consumer in a.consumer:
    imports = table("--show-modversions", consumer)
    for name in provider.keys() & imports.keys():
        if provider[name] != imports[name]:
            raise SystemExit("Provider CRC mismatch: " + name)
        used[name] = provider[name]
if not used:
    raise SystemExit("No shared provider exports")

lines = a.symbols.read_text().splitlines(keepends=True)
found = set()
for i, line in enumerate(lines):
    fields = line.split()
    if len(fields) >= 4 and fields[1] in used:
        name = fields[1]
        if name in found or fields[0] != used[name] or fields[2] != "vmlinux":
            raise SystemExit("Diagnostic symbol mismatch: " + name)
        fields[2] = a.provider.stem
        lines[i] = "\t".join(fields) + "\t\n"
        found.add(name)
if found != used.keys():
    raise SystemExit("Missing diagnostic provider symbols")
a.output.write_text("".join(lines))
print("Verified provider symbols:", len(found))
