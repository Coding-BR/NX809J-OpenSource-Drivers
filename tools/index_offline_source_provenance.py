#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Index source origins and pinned Kbuild inputs for the recorded offline batch."""
import hashlib
import json
from pathlib import Path
import re
import re

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def license_header(path):
    for line in path.read_text(errors="replace").splitlines()[:12]:
        if "SPDX-License-Identifier:" in line:
            return line.split("SPDX-License-Identifier:", 1)[1].strip().removesuffix("*/").strip()
    return None


def main():
    index = json.loads((ROOT / "validation/offline-provider-batch-index.json").read_text())
    origins = {}
    for path in (ROOT / "references/nx809j-boot-candidates").glob("*.json"):
        manifest = json.loads(path.read_text())
        for item in manifest.get("kernel_sources", []) + manifest.get("included_kernel_sources", []):
            if item.get("source_url"):
                origins[item["kernel_path"], item["sha256"]] = item
    def collect_kernel_origins(value):
        if isinstance(value, dict):
            if all(value.get(k) for k in ("kernel_path", "sha256", "source_url")):
                origins[value["kernel_path"], value["sha256"]] = value
            for child in value.values():
                collect_kernel_origins(child)
        elif isinstance(value, list):
            for child in value:
                collect_kernel_origins(child)
    collect_kernel_origins(json.loads(
        (ROOT / "references/nx809j-kernel-provider-batch/sources.json").read_text()))
    collect_kernel_origins(json.loads(
        (ROOT / "references/nx809j-kernel-snapshot-origins.json").read_text()))
    modules, kernel = {}, {}
    for name, entry in sorted(index.items()):
        ref = ROOT / entry["reference"]
        manifest = json.loads((ROOT / entry["boot_manifest"]).read_text())
        originals = {item["kernel_path"]: item for item in manifest.get("sources", [])}
        sources = []
        for item in json.loads((ref / "sources.json").read_text()):
            path = ROOT / item["path"]
            if sha(path) != item["sha256"]:
                raise SystemExit("Source hash mismatch: " + item["path"])
            original = originals.get(item["target"], {})
            if original.get("source_reference"):
                source_ref = json.loads((ROOT / original["source_reference"]).read_text())
                original = next((v for v in source_ref if v.get("path") == item["path"]), original)
            record = {"path": item["path"], "target": item["target"], "sha256": item["sha256"],
                      "license": license_header(path) or original.get("license"),
                      "upstream_url": original.get("source_url"),
                      "upstream_revision": original.get("revision")}
            if not record["upstream_revision"] and record["upstream_url"]:
                revision = re.search(r"[0-9a-f]{40}", record["upstream_url"])
                if revision:
                    record["upstream_revision"] = revision.group()
            if original.get("source_kind") == "reconstructed":
                record["generated_or_adapted"] = True
            if original and original.get("source_sha256", original.get("sha256")) != item["sha256"]:
                record.update(upstream_sha256=original.get("source_sha256", original.get("sha256")),
                              generated_or_adapted=True)
            if original.get("generator"):
                record["generator"] = original["generator"]
            if original.get("generator") == "tools/reconstruct_pinctrl_msm.py":
                record["base_and_donor"] = [
                    {"url": "https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/pinctrl/qcom/pinctrl-msm.c",
                     "sha256": "4955d032af3e6f4cdcd1d69de576aa229b0b44ab6afb898dfbb418200b1494b3"},
                    {"url": "https://raw.githubusercontent.com/szescxz/android_kernel_nubia_nx769j/90a9c609ce3d7eeeb38d21893555bef0e3598b64/drivers/pinctrl/qcom/pinctrl-msm.c",
                     "sha256": "574a4e0044ba097b08a892b1eea964fc7ff0be2ad2b396dbed5c3aa9e7984886"}]
            sources.append(record)
        donors = []
        for item in manifest.get("donor_sources", []):
            path = ROOT / item["local_path"]
            if sha(path) != item["sha256"]:
                raise SystemExit("Donor hash mismatch: " + str(path))
            donors.append({"path": item["local_path"], "sha256": item["sha256"],
                           "license": item.get("license") or license_header(path),
                           "upstream_url": item.get("source_url"), "upstream_revision": item.get("revision")})
        providers = json.loads((ref / "kernel-providers.json").read_text())
        kernel_keys = []
        for item in providers:
            key = item["kernel_path"] + "@" + item["sha256"]
            origin = origins.get((item["kernel_path"], item["sha256"]), {})
            kernel[key] = {"kernel_path": item["kernel_path"], "sha256": item["sha256"],
                           "upstream_url": origin.get("source_url"),
                           "upstream_revision": origin.get("revision"),
                           "license": origin.get("license"),
                           "source": "prepared local kernel snapshot"}
            kernel_keys.append(key)
        modules[name] = {"source_manifest": entry["boot_manifest"], "sources": sources,
                         "donors": donors, "kernel_inputs": kernel_keys,
                         "build_configuration": entry["reference"]}
    output = {"scope": "Sources used or reviewed for the recorded offline batch. Null origins remain unverified.",
              "modules": modules, "kernel_files": kernel}
    (ROOT / "references/offline-provider-source-provenance.json").write_text(
        json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(len(modules), "modules,", len(kernel), "kernel files")


if __name__ == "__main__":
    main()
