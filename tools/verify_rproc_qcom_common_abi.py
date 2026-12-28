#!/usr/bin/env python3
"""Compare imported Qualcomm transport CRCs to original provider exports."""
import argparse
import json
import subprocess

p = argparse.ArgumentParser(description=__doc__)
for name in ("stock", "candidate", "glink-smem", "glink", "smd"):
    p.add_argument("--" + name, required=True)
a = p.parse_args()

def table(path, flag):
    output = subprocess.check_output(["modprobe", flag, path], text=True)
    return {name: crc for crc, name in (line.split() for line in output.splitlines())}

stock, candidate = (table(x, "--show-modversions") for x in (a.stock, a.candidate))
providers = {
    "qcom_glink_smem": (a.glink_smem, ("qcom_glink_smem_register", "qcom_glink_smem_start",
        "qcom_glink_smem_unregister", "qcom_glink_smem_early_ssr_notify")),
    "qcom_glink": (a.glink, ("qcom_glink_ssr_notify",)),
    "qcom_smd": (a.smd, ("qcom_smd_register_edge", "qcom_smd_unregister_edge")),
}
results = {}
for provider, (path, names) in providers.items():
    exports = table(path, "--show-exports")
    results[provider] = {n: [stock.get(n), candidate.get(n), exports.get(n)] for n in names}
smem = [stock.get("qcom_smem_get"), candidate.get("qcom_smem_get")]
rows = [row for provider in results.values() for row in provider.values()] + [smem]
ok = all(None not in row and len(set(row)) == 1 for row in rows)
print(json.dumps({"match": ok, "provider_exports": results, "smem_crc_only": smem,
                  "smem_provider_binary_verified": False, "hardware_tested": False},
                 indent=2, sort_keys=True))
if not ok:
    raise SystemExit(1)
