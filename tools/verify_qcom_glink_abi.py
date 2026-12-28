#!/usr/bin/env python3
"""Compare PMIC GLINK imports with the original provider exports."""
import argparse
import json
import subprocess

def table(path, flag):
    output = subprocess.check_output(["modprobe", flag, path], text=True)
    return {name: crc for crc, name in (line.split() for line in output.splitlines())}

parser = argparse.ArgumentParser(description=__doc__)
for name in ("stock", "candidate", "provider"):
    parser.add_argument("--" + name, required=True)
parser.add_argument("--logging", action="store_true")
args = parser.parse_args()
stock, candidate = (table(p, "--show-modversions") for p in (args.stock, args.candidate))
provider = table(args.provider, "--show-exports")
glink = {name: [stock.get(name), candidate.get(name), provider.get(name)] for name in
         ("pmic_glink_register_client", "pmic_glink_unregister_client", "pmic_glink_write")}
logging = {name: [stock.get(name), candidate.get(name)] for name in
           ("ipc_log_context_create", "ipc_log_context_destroy", "ipc_log_string")} if args.logging else {}
ok = all(None not in values and len(set(values)) == 1
         for values in [*glink.values(), *logging.values()])
print(json.dumps({"match": ok, "qti_pmic_glink": glink, "logging_crc_only": logging,
                  "logging_provider_binary_verified": False if args.logging else None,
                  "hardware_tested": False}, indent=2, sort_keys=True))
if not ok:
    raise SystemExit(1)
