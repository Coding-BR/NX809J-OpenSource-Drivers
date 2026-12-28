#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check Goodix imports against the two locally available provider modules."""
import argparse
import hashlib
import json
from pathlib import Path
from audit_offline_candidate import exports, run, versions

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--stock", type=Path, required=True)
p.add_argument("--provider-dir", type=Path, required=True)
a = p.parse_args()
imports = versions(a.stock)
dependencies = set(run("modinfo", "-F", "depends", str(a.stock)).split(","))
providers = ("zlog_common", "panel_event_notifier")
if dependencies != set(providers):
    raise SystemExit("Stock dependencies changed")
report = {"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
          "providers": {}, "hardware_tested": False}
seen = set()
for provider in providers:
    path = a.provider_dir / (provider + ".ko")
    symbols = {name: crc for crc, name in (line.split() for line in exports(path))}
    used = imports.keys() & symbols.keys()
    if not used or seen & used or any(imports[n] != symbols[n] for n in used):
        raise SystemExit("Provider CRC mismatch: " + provider)
    seen.update(used)
    report["providers"][provider] = {
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "matching_imports": len(used)}
print(json.dumps(report, indent=2))
