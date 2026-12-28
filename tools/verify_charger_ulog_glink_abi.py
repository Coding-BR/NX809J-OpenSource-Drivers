#!/usr/bin/env python3
"""Check GLINK exports and diagnostic logging CRCs without device access."""
import argparse
import json
import subprocess

def table(path, flag):
    result = subprocess.check_output(["modprobe", flag, path], text=True)
    return {name: crc for crc, name in (line.split() for line in result.splitlines())}

p = argparse.ArgumentParser(description=__doc__)
for name in ("stock", "candidate", "provider"):
    p.add_argument("--" + name, required=True)
a = p.parse_args()
stock, candidate = (table(x, "--show-modversions") for x in (a.stock, a.candidate))
provider = table(a.provider, "--show-exports")
glink = {n: [stock.get(n), candidate.get(n), provider.get(n)] for n in
         ("pmic_glink_register_client", "pmic_glink_unregister_client", "pmic_glink_write")}
logging = {n: [stock.get(n), candidate.get(n)] for n in
           ("ipc_log_context_create", "ipc_log_context_destroy", "ipc_log_string")}
ok = all(None not in v and len(set(v)) == 1 for v in [*glink.values(), *logging.values()])
print(json.dumps({"match": ok, "qti_pmic_glink": glink, "logging_crc_only": logging,
                  "logging_provider_binary_verified": False, "hardware_tested": False},
                 indent=2, sort_keys=True))
if not ok:
    raise SystemExit(1)
