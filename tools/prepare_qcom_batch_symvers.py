#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Prepare diagnostic symbol ownership using original provider CRCs."""
import argparse
import json
from pathlib import Path
from audit_offline_candidate import exports, run, versions

p = argparse.ArgumentParser(description=__doc__)
for arg in ("symbols", "stock", "provider-dir", "output", "manifest"):
    p.add_argument("--" + arg, type=Path, required=True)
p.add_argument("--module", required=True)
p.add_argument("--allow-absent-own", action="store_true", help="Allow own exports already absent from the input table")
a = p.parse_args()
m = json.loads(a.manifest.read_text())["modules"][a.module]
imports = versions(a.stock)
deps = set(filter(None, run("modinfo", "-F", "depends", str(a.stock)).split(",")))
if deps != set(m["providers"]) | set(m["inferred"]):
    raise SystemExit("Original dependency list differs from manifest")
own = {name: crc for crc, name in (row.split() for row in exports(a.stock))}
owners = {}
for provider in m["providers"]:
    table = {name: crc for crc, name in
             (row.split() for row in exports(a.provider_dir / (provider + ".ko")))}
    used = imports.keys() & table.keys()
    if not used:
        raise SystemExit("No matching provider exports: " + provider)
    for name in used:
        if imports[name] != table[name] or name in owners:
            raise SystemExit("Provider CRC mismatch: " + name)
        owners[name] = provider
for provider, names in m["inferred"].items():
    for name in names:
        if name not in imports or name in owners:
            raise SystemExit("Invalid inferred import: " + name)
        owners[name] = provider
found, removed, result = set(), set(), []
for line in a.symbols.read_text().splitlines(keepends=True):
    fields = line.split()
    name = fields[1] if len(fields) >= 4 else None
    if name in own:
        if name in removed or fields[0] != own[name] or fields[2] not in ("vmlinux", a.stock.stem):
            raise SystemExit("Own export mismatch: " + name)
        removed.add(name)
        continue
    if name in owners:
        if name in found or fields[0] != imports[name] or fields[2] not in ("vmlinux", owners[name]):
            raise SystemExit("Diagnostic CRC mismatch: " + name)
        fields[2] = owners[name]
        line = "\t".join(fields) + "\t\n"
        found.add(name)
    result.append(line)
if found != owners.keys() or (not a.allow_absent_own and removed != own.keys()):
    raise SystemExit("Missing diagnostic symbols")
a.output.write_text("".join(result))
