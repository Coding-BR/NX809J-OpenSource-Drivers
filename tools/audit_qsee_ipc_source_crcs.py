#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Audit QSEE bridge imports against documented source builds and ownership."""
import argparse
import json
from pathlib import Path
from audit_pci_msm_source_crcs import ROOT, REPORTS, audit, sha

STOCK_SHA = "16c09dd288c005909e3ca0187fe3bd7533f0635689e4dd43dd316be7c18e2244"
OWNERS = "validation/qsee-ipc-irq-bridge-abi-owners.json"
KERNEL_REPORT = "validation/btfmcodec-kernel-abis.json"
KERNEL_MANIFEST = "references/nx809j-btfm-rmnet-kernel-probe/sources.json"


def collect(stock):
    result = audit(stock, STOCK_SHA, (*REPORTS, KERNEL_REPORT), {KERNEL_REPORT: KERNEL_MANIFEST})
    owners = json.loads((ROOT / OWNERS).read_text())["stock_imports_and_live_exports"]
    if set(result["matched"]) != set(owners) | {"module_layout"}:
        raise ValueError("Incomplete source or ownership evidence")
    for name, entry in result["matched"].items():
        if name in owners and owners[name]["stock_crc"] != entry["crc"]:
            raise ValueError("Ownership CRC mismatch: " + name)
        entry["owner"] = owners.get(name, {}).get("owner", "vmlinux")
    result["ownership_evidence_sha256"] = sha((ROOT / OWNERS).read_bytes())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--symvers", type=Path, required=True)
    args = parser.parse_args()
    result = collect(args.stock)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    args.symvers.write_text("".join(
        f"{entry['crc']}\t{name}\t{entry['owner']}\tEXPORT_SYMBOL\t\n"
        for name, entry in sorted(result["matched"].items())))
    print("Source CRC matches:", result["source_crc_matches"], "/", result["import_count"])


if __name__ == "__main__":
    main()
