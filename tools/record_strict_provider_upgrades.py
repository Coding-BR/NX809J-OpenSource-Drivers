#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Record verified strict upgrades without replacing earlier comparison evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--module", action="append", required=True, help="module=reference")
    args = parser.parse_args()
    directory = ROOT / "validation/strict-provider-upgrades"
    directory.mkdir(exist_ok=True)
    index_path = directory / "index.json"
    index = json.loads(index_path.read_text()) if index_path.exists() else {}
    for spec in args.module:
        name, reference = spec.split("=", 1)
        if not re.fullmatch(r"[a-z0-9_][a-z0-9_-]*", name) or not re.fullmatch(r"nx809j-[a-z0-9-]+", reference):
            raise SystemExit("Invalid module or reference")
        folder = args.cache / name
        cert = json.loads((folder / "cache-certificate.json").read_text())
        report_path = folder / "report.json"
        candidate = folder / "module" / (name + ".ko")
        if sha(report_path) != cert["report_sha256"] or sha(candidate) != cert["candidate_sha256"]:
            raise SystemExit("Invalid cache: " + name)
        report = json.loads(report_path.read_text())
        config_path = ROOT / "references" / reference / "diagnostic.json"
        config = json.loads(config_path.read_text())
        if not (config_path.parent / "evidence.json").is_file():
            raise SystemExit("Missing source evidence: " + reference)
        if (not config.get("require_source_match") or report["state"] != "offline_source_match"
                or report["matching_raw_functions"] != report["function_count"]
                or not all(report.get(k) for k in ("versions_match", "exports_match",
                                                    "normalized_runtime_match", "dependencies_match"))):
            raise SystemExit("Not a strict source match: " + name)
        if not all((folder / artifact).is_file() for artifact in ("functions.json", "runtime.json")):
            raise SystemExit("Missing comparison evidence: " + name)
        key = name.replace("_", "-")
        target = directory / key
        target.mkdir(exist_ok=True)
        for artifact in ("functions.json", "runtime.json", "symbol-order-runtime.json", "kcfi.json", "data-exports.json",
                         "emulation-callbacks.json", "emulation-initialization.json"):
            if (folder / artifact).is_file():
                shutil.copyfile(folder / artifact, target / artifact)
        output = ROOT / "validation" / (key + "-strict-upgrade-candidate.json")
        shutil.copyfile(report_path, output)
        index[key] = {"module": name, "reference": str(config_path.parent.relative_to(ROOT)),
                      "report": str(output.relative_to(ROOT)), "report_sha256": sha(output),
                      "comparisons": str(target.relative_to(ROOT)),
                      "functions": report["function_count"], "exports": report["matching_export_count"],
                      "kernel_imports": report["kernel_source_imports"],
                      "module_imports": len(report.get("source_provider_imports", {})),
                      "source_evidence": str((config_path.parent / "evidence.json").relative_to(ROOT))}
    index_path.write_text(json.dumps(index, indent=2, sort_keys=True) + "\n")
    print(len(index), "strict upgrades recorded")


if __name__ == "__main__":
    main()
