#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the ADSP sleep monitor's SMEM import against a local type probe."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

p = argparse.ArgumentParser(description=__doc__)
for name in ("stock", "probe", "audit"):
    p.add_argument("--" + name, type=Path, required=True)
a = p.parse_args()
stock_versions = subprocess.check_output(
    ["modprobe", "--show-modversions", str(a.stock)], text=True)
stock = {name: crc for crc, name in (line.split() for line in stock_versions.splitlines())}
probe = {name: crc for crc, name, *_ in
         (line.split() for line in a.probe.read_text().splitlines())}
deps = set(subprocess.check_output(
    ["modinfo", "-F", "depends", str(a.stock)], text=True).strip().split(","))
audit = json.loads(a.audit.read_text())
assert "smem" in deps
assert audit["stock_sha256"] == hashlib.sha256(a.stock.read_bytes()).hexdigest()
assert audit["inferred_providers"] == {"smem": ["qcom_smem_get"]}
assert stock["qcom_smem_get"] == probe["qcom_smem_get"]
print(json.dumps({
    "stock_sha256": audit["stock_sha256"],
    "candidate_sha256": audit["candidate_sha256"],
    "probe_symvers_sha256": hashlib.sha256(a.probe.read_bytes()).hexdigest(),
    "symbol": "qcom_smem_get",
    "stock_crc": stock["qcom_smem_get"],
    "probe_crc": probe["qcom_smem_get"],
    "type_crc_match": True,
    "stock_dependencies": sorted(deps),
    "provider": "smem",
    "provider_ownership": "inferred from dependency and source; provider binary not collected",
    "kernel_acceptance_tested": False,
    "hardware_tested": False,
    "device_access": False,
}, indent=2))
