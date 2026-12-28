#!/usr/bin/env python3
"""Compare qce50 imports with the original SPS provider exports locally."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

def table(path, option):
    text = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in text.splitlines())}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

p = argparse.ArgumentParser(description=__doc__)
for name in ("stock", "candidate", "provider"):
    p.add_argument("--" + name, type=Path, required=True)
a = p.parse_args()
old = table(a.stock, "--show-modversions")
new = table(a.candidate, "--show-modversions")
provider = table(a.provider, "--show-exports")
names = sorted(name for name in old if name.startswith("sps_"))
if not names:
    raise SystemExit("No SPS imports found")
checks = {name: {"stock_import": old.get(name), "candidate_import": new.get(name),
                 "stock_provider_export": provider.get(name)} for name in names}
ok = all(len(set(values.values())) == 1 and None not in values.values() for values in checks.values())
ok = ok and {n for n in new if n.startswith("sps_")} == set(names)
print(json.dumps({"match": ok, "stock_sha256": digest(a.stock),
                  "candidate_sha256": digest(a.candidate), "provider_sha256": digest(a.provider),
                  "imports": checks, "hardware_tested": False}, indent=2, sort_keys=True))
if not ok:
    raise SystemExit(1)
