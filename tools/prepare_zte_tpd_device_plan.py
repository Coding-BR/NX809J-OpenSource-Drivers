#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Select pinned kernel sources for a device-config touchscreen CRC build."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    output = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in output.splitlines())}

CONFIG = "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"
STOCK = "a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "config", "stock", "output", "provenance"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    if sha(a.config) != CONFIG or sha(a.stock) != STOCK:
        raise SystemExit("Unexpected configuration or stock module")
    imports = versions(a.stock, "--show-modversions")
    candidates = {}

    def add(symbol, source, digest, evidence, crc=None, target=None, priority=0):
        if symbol not in imports or (crc is not None and crc != imports[symbol]):
            return
        path = Path(source)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("Invalid source path")
        actual = a.kernel / path
        if not actual.is_file() or sha(actual) != digest:
            return
        target = target or str(path.with_suffix(".o"))
        candidates.setdefault(symbol, []).append((priority, source, digest, target, evidence))

    for path in sorted((ROOT / "references").glob("*/*kernel*crc*plan*.json")):
        if path == ROOT / "references/nx809j-zte-tpd/device-kernel-crc-plan-20270101.json":
            continue
        plan = json.loads(path.read_text())
        if not isinstance(plan, dict):
            continue
        for obj in plan.get("objects", []):
            for symbol, crc in obj["symbols"].items():
                add(symbol, obj["source"], obj["sha256"], str(path.relative_to(ROOT)),
                    crc, obj["target"], 0)
    audit_path = "validation/pci-msm-drv-source-crc-audit.json"
    audit = json.loads((ROOT / audit_path).read_text())
    for symbol, row in audit["matched"].items():
        if row["kind"] == "source_built_kernel":
            add(symbol, row["source"], row["source_sha256"], audit_path, row["crc"], priority=1)
    for path in sorted((ROOT / "references").glob("*/kernel-providers.json")):
        for row in json.loads(path.read_text()):
            if "build_target" not in row:
                continue
            for symbol in row.get("symbols", {}):
                add(symbol, row["kernel_path"], row["sha256"], str(path.relative_to(ROOT)),
                    target=row["build_target"],
                priority=-1 if row["kernel_path"] == "arch/arm64/lib/strchr.S" else 2)
    extra = "references/nx809j-zte-tpd/device-extra-kernel-sources-20270101.json"
    for row in json.loads((ROOT / extra).read_text()):
        for symbol in row["symbols"]:
            add(symbol, row["kernel_path"], row["sha256"], extra,
                target=row["build_target"],
                priority=-1 if row["kernel_path"] == "arch/arm64/lib/strchr.S" else 2)
    objects, selected = {}, {}
    for symbol, options in sorted(candidates.items()):
        priority, source, digest, target, evidence = sorted(options)[0]
        if target in objects and objects[target]["source"] != source:
            raise ValueError("Conflicting target: " + target)
        obj = objects.setdefault(target, {"source": source, "sha256": digest,
                                          "target": target, "symbols": {}})
        obj["symbols"][symbol] = imports[symbol]
        selected[symbol] = {"source": source, "evidence": evidence,
                            "prior_crc_evidence": priority < 2}
    plan = {"stock_sha256": STOCK, "kernel_config_sha256": CONFIG,
            "objects": [objects[t] for t in sorted(objects)]}
    provenance = {"scope": "Pinned source selection. CRCs require compilation to verify.",
                  "stock_sha256": STOCK, "config_sha256": CONFIG,
                  "symbols": selected, "unassigned": sorted(imports.keys() - selected.keys())}
    for path, data in ((a.output, plan), (a.provenance, provenance)):
        path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    print(f"Selected {len(selected)}/{len(imports)} imports in {len(objects)} objects")


if __name__ == "__main__":
    main()
