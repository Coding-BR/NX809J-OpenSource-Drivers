#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify BAM DMA imports against freshly generated kernel CRCs and IPC evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
STOCK_SHA = "fc2214030a88f0920281e6bf6b79721e5407f5379c7ea51c8def941a2c1601e2"
MANIFEST = "references/nx809j-bam-dma-source-abi/kernel-providers.json"
IPC = "validation/sm8850-vendor-provider-batch-abis.json"
IPC_SYMBOLS = ("ipc_log_context_create", "ipc_log_context_destroy", "ipc_log_string")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def entries(kernel):
    manifest = json.loads((ROOT / MANIFEST).read_text())
    provenance = {}
    for path in ("references/offline-provider-source-provenance.json",
                 "references/strict-legacy-kernel-provenance.json"):
        for entry in json.loads((ROOT / path).read_text())["kernel_files"].values():
            provenance.setdefault((entry["kernel_path"], entry["sha256"]), (path, entry))
    for entry in manifest:
        path = entry["kernel_path"]
        if sha(kernel / path) != entry["sha256"] or (path, entry["sha256"]) not in provenance:
            raise ValueError("Unverified kernel source: " + path)
    return manifest, provenance


def collect(kernel, out, stock, ipc_provider):
    if sha(stock) != STOCK_SHA:
        raise ValueError("Unexpected BAM DMA module")
    manifest, provenance = entries(kernel)
    lines = subprocess.check_output(["modprobe", "--show-modversions", str(stock)], text=True)
    imports = {name: crc for crc, name in (line.split() for line in lines.splitlines())}
    symbols = {}
    for entry in manifest:
        path = entry["kernel_path"]
        obj = Path(path).with_suffix(".o")
        cmd = out / obj.parent / ("." + obj.name + ".cmd")
        generated = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", cmd.read_text(), re.M))
        record, source = provenance[(path, entry["sha256"])]
        for name, expected in entry["symbols"].items():
            if generated.get(name) != expected or (name in imports and imports[name] != expected):
                raise ValueError("Kernel CRC mismatch: " + name)
            if name in imports:
                symbols[name] = {"compiled_crc": expected, "source": path,
                                 "source_sha256": entry["sha256"], "source_record": record,
                                 "upstream_url": source.get("upstream_url") or source["source_url"],
                                 "kind": "source_built_kernel"}
    ipc_source = json.loads((ROOT / "references/nx809j-ipc-logging-abi/sources.json").read_text())[0]
    ipc = json.loads((ROOT / IPC).read_text())["symbols"]
    provider_report_path = "validation/qcom-ipc-logging-strict-upgrade-candidate.json"
    provider_report = json.loads((ROOT / provider_report_path).read_text())
    if sha(ROOT / "drivers/qcom_ipc_logging/kernel/trace/ipc_logging.c") != ipc_source["sha256"]:
        raise ValueError("IPC source does not match its recorded provenance")
    if (provider_report["state"] != "offline_source_match"
            or sha(ipc_provider) != provider_report["candidate_sha256"]):
        raise ValueError("Unverified IPC provider")
    export_lines = subprocess.check_output(
        ["modprobe", "--show-exports", str(ipc_provider)], text=True)
    exports = {name: crc for crc, name in (line.split() for line in export_lines.splitlines())}
    for name in IPC_SYMBOLS:
        item = ipc[name]
        if (item["compiled_crc"] != imports[name] or exports.get(name) != imports[name]
                or item["source"] != "kernel/trace/ipc_logging.c"):
            raise ValueError("IPC CRC mismatch: " + name)
        symbols[name] = {"compiled_crc": item["compiled_crc"], "source": item["source"],
                         "source_sha256": ipc_source["sha256"], "source_record":
                         "references/nx809j-ipc-logging-abi/sources.json",
                         "upstream_url": ipc_source["source_url"], "kind": "source_built_module_export",
                         "provider_sha256": provider_report["candidate_sha256"],
                         "provider_report": provider_report_path}
    if symbols.keys() != imports.keys():
        raise ValueError("Incomplete import evidence: " + str(sorted(imports.keys() - symbols.keys())))
    return {"stock_sha256": STOCK_SHA, "import_count": len(imports), "symbols": symbols,
            "kernel_manifest_sha256": sha(ROOT / MANIFEST), "ipc_report_sha256": sha(ROOT / IPC),
            "scope": "Kernel objects checked against local Kbuild output; IPC exports checked against a source-built, offline-matched provider."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kernel-source", type=Path, required=True)
    parser.add_argument("--kernel-out", type=Path, required=True)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--ipc-provider", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = collect(args.kernel_source, args.kernel_out, args.stock, args.ipc_provider)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print("Source CRC matches", result["import_count"])


if __name__ == "__main__":
    main()
