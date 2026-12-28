#!/usr/bin/env python3
"""Verify available sys_pm_vx providers and record the missing AOSS provider."""
import argparse
import json
from pathlib import Path
import subprocess

def table(path, flag):
    text = subprocess.check_output(["modprobe", flag, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in text.splitlines())}

p = argparse.ArgumentParser(description=__doc__)
for name in ("stock", "candidate", "stats-provider"):
    p.add_argument("--" + name, type=Path, required=True)
a = p.parse_args()
old, new = table(a.stock, "--show-modversions"), table(a.candidate, "--show-modversions")
stats = table(a.stats_provider, "--show-exports")
verified = {n: {"stock_import": old.get(n), "candidate_import": new.get(n),
                "provider_export": stats.get(n)} for n in
            ("has_system_slept", "has_subsystem_slept", "subsystem_sleep_debug_enable")}
inferred = {n: {"stock_import": old.get(n), "candidate_import": new.get(n),
                "inferred_owner": "qcom_aoss", "provider_binary_verified": False}
            for n in ("qmp_get", "qmp_put", "qmp_send")}
ok = (all(None not in x.values() and len(set(x.values())) == 1 for x in verified.values())
      and all(x["stock_import"] and x["stock_import"] == x["candidate_import"] for x in inferred.values()))
print(json.dumps({"match": bool(ok), "verified_stats": verified, "inferred_aoss": inferred,
                  "hardware_tested": False}, indent=2, sort_keys=True))
if not ok:
    raise SystemExit(1)
