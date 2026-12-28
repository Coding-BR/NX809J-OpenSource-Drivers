#!/usr/bin/env python3
"""Compare QCE consumer CRCs against stock and rebuilt QCE provider exports."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

def table(path, option):
    out = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in out.splitlines())}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

p = argparse.ArgumentParser(description=__doc__)
for name in ("stock", "candidate", "stock-provider", "candidate-provider"):
    p.add_argument("--" + name, type=Path, required=True)
a = p.parse_args()
old = table(a.stock, "--show-modversions")
new = table(a.candidate, "--show-modversions")
provider = table(a.stock_provider, "--show-exports")
rebuilt = table(a.candidate_provider, "--show-exports")
names = sorted(n for n in old if n.startswith("qce_"))
if not names:
    raise SystemExit("No QCE imports found")
checks = {n: {"stock_import": old.get(n), "candidate_import": new.get(n),
              "stock_provider_export": provider.get(n), "candidate_provider_export": rebuilt.get(n)}
          for n in names}
ok = all(None not in v.values() and len(set(v.values())) == 1 for v in checks.values())
ok = ok and {n for n in new if n.startswith("qce_")} == set(names)
print(json.dumps({"match": ok, "sha256": {k: digest(v) for k,v in vars(a).items()},
                  "imports": checks, "memory_provider_verified": False, "hardware_tested": False},
                 indent=2, sort_keys=True))
if not ok:
    raise SystemExit(1)
