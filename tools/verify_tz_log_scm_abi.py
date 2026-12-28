#!/usr/bin/env python3
"""Verify TZ log SCM type-probe CRCs and the original TME provider."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

def table(path, flag):
    out = subprocess.check_output(["modprobe", flag, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in out.splitlines())}

def symvers(path):
    return {parts[1]: parts[0] for line in path.read_text().splitlines()
            if len(parts := line.split()) >= 2}

p=argparse.ArgumentParser(description=__doc__)
for name in ("stock","candidate","probe-symvers","tmecom-provider"):
    p.add_argument("--"+name,type=Path,required=True)
a=p.parse_args()
old=table(a.stock,"--show-modversions")
new=table(a.candidate,"--show-modversions")
probe=symvers(a.probe_symvers)
tme=table(a.tmecom_provider,"--show-exports")
checks={n: {"stock_import":old.get(n),"candidate_import":new.get(n),"probe_export":crc}
        for n,crc in probe.items() if n.startswith("qcom_scm_")}
tme_check={"stock_import":old.get("tmelog_process_request"),
           "candidate_import":new.get("tmelog_process_request"),
           "provider_export":tme.get("tmelog_process_request")}
ok=len(checks)==7 and all(None not in v.values() and len(set(v.values()))==1 for v in [*checks.values(),tme_check])
print(json.dumps({"match":ok,"scm_type_probe":checks,"tmelog":tme_check,
                  "probe_symvers_sha256":hashlib.sha256(a.probe_symvers.read_bytes()).hexdigest(),
                  "scm_provider_binary_verified":False,"hardware_tested":False},indent=2,sort_keys=True))
if not ok: raise SystemExit(1)
