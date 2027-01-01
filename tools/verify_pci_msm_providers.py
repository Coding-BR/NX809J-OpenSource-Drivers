#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify PCIe provider ownership, source CRCs and diagnostic symbol table."""
import argparse
import json
from pathlib import Path

from audit_pci_ipc_device import ROOT, sha, versions
from audit_pci_provider_ownership import build

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--stock", type=Path, required=True)
p.add_argument("--provider-dir", type=Path, required=True)
p.add_argument("--symvers", type=Path, required=True)
a = p.parse_args()
evidence = build()
saved = json.loads((ROOT / "validation/pci-provider-source-ownership-20270101.json").read_text())
if evidence != saved:
    raise SystemExit("Stale PCIe ownership evidence")
imports = versions(a.stock, "--show-modversions")
expected = json.loads((ROOT / "validation/pci-msm-device-config-linked-20270101.json").read_text())
if sha(a.stock) != expected["stock_sha256"]:
    raise SystemExit("Unexpected stock PCIe module")
table = {fields[1]: fields[0] for line in a.symvers.read_text().splitlines()
         if len(fields := line.split()) >= 4}
for symbol, record in evidence["symbols"].items():
    if imports.get(symbol) != record["crc"] or table.get(symbol) != record["crc"]:
        raise SystemExit("PCIe provider CRC mismatch: " + symbol)
available = {}
for provider, file in (("pcie_pdc", "pcie-pdc.ko"), ("rproc_qcom_common", "rproc_qcom_common.ko")):
    path = a.provider_dir / file
    exports = versions(path, "--show-exports")
    for symbol, record in evidence["symbols"].items():
        if record["provider"] == provider and exports.get(symbol) != record["crc"]:
            raise SystemExit("Provider binary CRC mismatch: " + symbol)
    available[provider] = sha(path)
print(json.dumps({"stock_sha256": sha(a.stock), "source_verified_imports": len(evidence["symbols"]),
                  "live_ownership_observed": True, "provider_binary_sha256": available,
                  "hardware_tested": False}, indent=2))
