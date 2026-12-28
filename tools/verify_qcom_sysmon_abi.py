#!/usr/bin/env python3
"""Check sysmon's QMI and remoteproc provider CRCs against local modules."""
import argparse
import json
from pathlib import Path
import subprocess

def table(path, flag):
    output = subprocess.check_output(["modprobe", flag, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in output.splitlines())}

p = argparse.ArgumentParser(description=__doc__)
for name in ("stock", "candidate", "qmi-provider", "rproc-provider"):
    p.add_argument("--" + name, required=True, type=Path)
a = p.parse_args()
old, new = table(a.stock, "--show-modversions"), table(a.candidate, "--show-modversions")
checks = {}
for label, path, names in (
    ("qmi_helpers", a.qmi_provider, ("qmi_handle_init", "qmi_add_lookup", "qmi_txn_init",
      "qmi_send_request", "qmi_txn_wait", "qmi_txn_cancel", "qmi_handle_release", "qmi_response_type_v01_ei")),
    ("rproc_qcom_common", a.rproc_provider, ("__tracepoint_rproc_qcom_event",
      "__traceiter_rproc_qcom_event")),
):
    provider = table(path, "--show-exports")
    checks[label] = {n: {"stock_import": old.get(n), "candidate_import": new.get(n),
                         "provider_export": provider.get(n)} for n in names}
ok = all(None not in values.values() and len(set(values.values())) == 1
         for group in checks.values() for values in group.values())
print(json.dumps({"match": ok, "providers": checks, "hardware_tested": False}, indent=2, sort_keys=True))
if not ok:
    raise SystemExit(1)
