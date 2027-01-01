#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Cross-check PCIe provider ownership against live labels and source-built CRCs."""
import argparse
import hashlib
import json
from pathlib import Path

from collect_pci_provider_ownership import EXPECTED
from audit_pci_ipc_device import ROOT, sha, versions

LIVE = "validation/pci-provider-live-ownership-20270101.json"
IPC = "validation/pci-ipc-device-config-20270101.json"
PROVIDERS = "validation/pci-msm-provider-source-abis.json"
RPROC = "validation/pci-msm-device-config-rproc-export-20270101.json"


def read(path):
    return json.loads((ROOT / path).read_text())


def build():
    live, ipc, providers, rproc = map(read, (LIVE, IPC, PROVIDERS, RPROC))
    if (live["device"] != "NX809J" or live["source"] != "/proc/kallsyms"
            or live["device_writes"] is not False or set(live["symbols"]) != set(EXPECTED)):
        raise ValueError("Invalid live evidence")
    records = {}
    for symbol, owner in EXPECTED.items():
        observed = live["symbols"][symbol]
        if observed != {"provider": owner, "export_marker": True, "crc_marker": True}:
            raise ValueError("Unexpected live ownership: " + symbol)
        if owner == "qcom_ipc_logging":
            crc = ipc["builds"][0]["exports"][symbol]
            if (crc != ipc["builds"][1]["exports"][symbol]
                    or crc != ipc["pci_logging_imports"][symbol]):
                raise ValueError("IPC CRC mismatch: " + symbol)
            evidence = IPC
        elif owner == "rproc_qcom_common":
            crc = rproc["generated_crcs"][0]
            if not rproc["matching"] or any(c != crc for c in rproc["generated_crcs"] + [rproc["stock_crc"]]):
                raise ValueError("Remoteproc CRC mismatch")
            evidence = RPROC
        else:
            item = providers["symbols"][symbol]
            if item["provider"].replace("-", "_") != owner:
                raise ValueError("Source provider differs: " + symbol)
            if sha(ROOT / item["source"]) != item["source_sha256"]:
                raise ValueError("Source changed: " + symbol)
            if sha(ROOT / item["report"]) != item["report_sha256"]:
                raise ValueError("Provider report changed: " + symbol)
            crc, evidence = item["compiled_crc"], PROVIDERS
        records[symbol] = {"provider": owner, "crc": crc, "source_evidence": evidence}
    return {"scope": "Live ownership markers plus source-built CRC evidence. "
            "Ownership does not verify runtime equivalence of providers.",
            "inputs_sha256": {path: sha(ROOT / path) for path in (LIVE, IPC, PROVIDERS, RPROC)},
            "symbols": records}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    report = build()
    linked = read("validation/pci-msm-device-config-linked-20270101.json")
    if sha(a.stock) != linked["stock_sha256"]:
        raise SystemExit("Unexpected stock PCIe module")
    imports = versions(a.stock, "--show-modversions")
    for symbol, record in report["symbols"].items():
        if imports.get(symbol) != record["crc"]:
            raise SystemExit("Stock PCIe import differs: " + symbol)
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Matched {len(report['symbols'])} observed provider assignments and source CRCs")


if __name__ == "__main__":
    main()
