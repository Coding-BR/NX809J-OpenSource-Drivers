#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check available ICNSS2 provider CRCs and record inferred ownership."""
import argparse
import hashlib
import json
from pathlib import Path
from audit_offline_candidate import exports, run, versions

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--stock", type=Path, required=True)
p.add_argument("--provider-dir", type=Path, required=True)
p.add_argument("--symvers", type=Path, required=True)
args = p.parse_args()
imports = versions(args.stock)
dependencies = set(run("modinfo", "-F", "depends", str(args.stock)).split(","))
available = ("qcom_ramdump", "pdr_interface", "cnss_prealloc",
             "rproc_qcom_common", "wlan_firmware_service", "qmi_helpers")
inferred = {
    "qcom_ipc_logging": ("ipc_log_string", "ipc_log_context_create", "ipc_log_context_destroy"),
    "socinfo": ("socinfo_get_serial_number",),
    "pinctrl-msm": ("msm_gpio_mpm_wake_set",),
    "qcom_aoss": ("qmp_get", "qmp_put", "qmp_send"),
}
if dependencies != set(available) | inferred.keys():
    raise SystemExit("Stock dependency list changed")
table = {fields[1]: fields[0] for line in args.symvers.read_text().splitlines()
         if len(fields := line.split()) >= 4}
report = {"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
          "available": {}, "inferred": {}, "hardware_tested": False}
seen = set()
for provider in available:
    path = args.provider_dir / (provider + ".ko")
    symbols = {name: crc for crc, name in (line.split() for line in exports(path))}
    used = imports.keys() & symbols.keys()
    if not used or seen & used or any(imports[n] != symbols[n] for n in used):
        raise SystemExit("Provider CRC mismatch: " + provider)
    seen.update(used)
    report["available"][provider] = {
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "matching_imports": len(used)}
for provider, names in inferred.items():
    if any(n in seen or n not in imports or table.get(n) != imports[n] for n in names):
        raise SystemExit("Inferred CRC mismatch: " + provider)
    seen.update(names)
    report["inferred"][provider] = {n: imports[n] for n in names}
print(json.dumps(report, indent=2))
