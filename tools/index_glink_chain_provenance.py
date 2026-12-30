#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Index pinned sources for the pending GLINK/remoteproc strict chain."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("qcom-glink", "qcom-glink-smem", "rproc-qcom-common", "qcom-sysmon")


def read(path):
    return json.loads((ROOT / path).read_text())


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def main():
    known = read("references/offline-provider-source-provenance.json")["kernel_files"]
    for item in read("references/nx809j-glink-chain-kernel-origins.json"):
        known[item["kernel_path"] + "@" + item["sha256"]] = item
    result = {}
    for name in NAMES:
        ref = "references/nx809j-" + name + "-source-abi"
        manifest = "references/nx809j-" + name + "/sources.json"
        raw = read(manifest)
        entries = raw if isinstance(raw, list) else raw["used"]
        by_path = {x["path"]: x for x in entries}
        if name == "qcom-glink-smem":
            by_path["drivers/qcom_glink_smem/qcom_glink_smem.c"] = entries[0]
        sources = []
        for item in read(ref + "/sources.json"):
            if sha(item["path"]) != item["sha256"]:
                raise SystemExit("Source hash mismatch: " + item["path"])
            original = by_path.get(item["path"], {})
            sources.append({**item, "upstream_url": original.get("source_url") or original.get("url"),
                            "upstream_sha256": original.get("source_sha256") or original.get("sha256"),
                            "license": original.get("license"),
                            "generated_kbuild": item["target"] == "Makefile"})
        kernel = []
        inputs = read(ref + "/kernel-providers.json") + read(ref + "/diagnostic.json").get("included_kernel_sources", [])
        for item in inputs:
            key = item["kernel_path"] + "@" + item["sha256"]
            if key not in known:
                raise SystemExit("Missing kernel origin: " + key)
            kernel.append(known[key])
        result[name] = {"source_manifest": manifest, "sources": sources, "kernel_inputs": kernel}
    target = ROOT / "references/glink-chain-source-provenance.json"
    target.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(len(result), "modules indexed")


if __name__ == "__main__":
    main()
