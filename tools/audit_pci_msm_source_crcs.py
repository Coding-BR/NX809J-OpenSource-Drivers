#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Match PCIe imports against previously compiled, documented source CRCs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
STOCK_SHA = "de56bb5b8b1cca09f07a0d45fc44b03d7d39498fc50d9e3bd2d72f813ce6ca67"
REPORTS = (
    "validation/kernel-provider-batch-abis.json",
    "validation/smmu-generic-kernel-provider-abis.json",
    "validation/ipc-kernel-provider-abis.json",
    "validation/sm8850-vendor-provider-batch-abis.json",
    "validation/pci-msm-kernel-source-abis.json",
    "validation/pci-msm-provider-source-abis.json",
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def audit(stock):
    if sha(stock.read_bytes()) != STOCK_SHA:
        raise ValueError("Unexpected stock module")
    versions = {name: crc for crc, name in (line.split() for line in subprocess.check_output(
        ["modprobe", "--show-modversions", str(stock)], text=True).splitlines())}
    provenance = json.loads((ROOT / "references/offline-provider-source-provenance.json").read_text())
    kernel_paths = {}
    for entry in provenance["kernel_files"].values():
        kernel_paths.setdefault(entry["kernel_path"], []).append(entry)
    pinned = {entry["kernel_path"]: entry for entry in json.loads(
        (ROOT / "references/nx809j-pci-msm-kernel-probe/sources.json").read_text())}
    ipc_source = json.loads((ROOT / "references/nx809j-ipc-logging-abi/sources.json").read_text())[0]
    matched, reports = {}, {}
    for path in REPORTS:
        data = (ROOT / path).read_bytes()
        reports[path] = sha(data)
        for name, entry in json.loads(data)["symbols"].items():
            if name not in versions or entry.get("compiled_crc") != versions[name]:
                continue
            source = entry["source"]
            vendor = path == "validation/sm8850-vendor-provider-batch-abis.json"
            if path == "validation/pci-msm-provider-source-abis.json":
                source_record = entry["source_record"]
                source_hash, source_url = entry["source_sha256"], entry["upstream_url"]
                if sha((ROOT / source).read_bytes()) != source_hash:
                    raise ValueError("Provider source hash mismatch: " + source)
            elif vendor:
                if source != "kernel/trace/ipc_logging.c":
                    raise ValueError("Untracked vendor source: " + source)
                source_record = "references/nx809j-ipc-logging-abi/sources.json"
                source_hash, source_url = ipc_source["sha256"], ipc_source["source_url"]
            elif path == "validation/pci-msm-kernel-source-abis.json":
                if source not in pinned:
                    raise ValueError("Untracked PCIe kernel source: " + source)
                source_record = "references/nx809j-pci-msm-kernel-probe/sources.json"
                source_hash, source_url = pinned[source]["sha256"], pinned[source]["source_url"]
            else:
                records = kernel_paths.get(source, [])
                if len(records) != 1:
                    raise ValueError("Missing or ambiguous kernel source: " + source)
                source_record = "references/offline-provider-source-provenance.json"
                source_hash, source_url = records[0]["sha256"], records[0]["upstream_url"]
            if name in matched:
                continue
            matched[name] = {"crc": versions[name], "source": source, "report": path,
                             "source_record": source_record,
                             "source_sha256": source_hash, "upstream_url": source_url,
                             "kind": "source_built_vendor" if vendor else
                                     entry.get("kind", "source_built_kernel")}
    return {"stock_sha256": STOCK_SHA, "import_count": len(versions),
            "source_crc_matches": len(matched), "report_sha256": reports,
            "matched": matched, "without_source_crc": sorted(versions.keys() - matched.keys()),
            "scope": "Previously compiled CRC evidence. Provider ownership and device configuration remain separate checks."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.stock)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in ("import_count", "source_crc_matches")}))


if __name__ == "__main__":
    main()
