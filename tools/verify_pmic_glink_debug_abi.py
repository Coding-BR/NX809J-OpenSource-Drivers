#!/usr/bin/env python3
"""Verify PMIC GLINK debug imports against the original provider exports."""
import argparse
import json
from pathlib import Path
import subprocess

def table(path, flag):
    out = subprocess.check_output(["modprobe", flag, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in out.splitlines())}

p = argparse.ArgumentParser(description=__doc__)
for name in ("stock", "candidate", "provider"):
    p.add_argument("--" + name, type=Path, required=True)
a = p.parse_args()
old, new = table(a.stock, "--show-modversions"), table(a.candidate, "--show-modversions")
provider = table(a.provider, "--show-exports")
checks = {n: {"stock_import": old.get(n), "candidate_import": new.get(n),
              "provider_export": provider.get(n)} for n in
          ("pmic_glink_register_client", "pmic_glink_unregister_client", "pmic_glink_write")}
ok = all(None not in v.values() and len(set(v.values())) == 1 for v in checks.values())
print(json.dumps({"match": ok, "qti_pmic_glink": checks, "hardware_tested": False}, indent=2, sort_keys=True))
if not ok:
    raise SystemExit(1)
