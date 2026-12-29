#!/usr/bin/env python3
"""Verify a local boot-module candidate against its original module."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from audit_stock_provider_abis import read_versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "runtime", "functions", "providers", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--layout", type=Path, help="Additional layout-normalized comparison")
    p.add_argument("--allow-partial", action="store_true",
                   help="Record divergent code or runtime sections as a partial diagnostic")
    a = p.parse_args()
    comparisons = {}
    for option in ("--show-modversions", "--show-exports"):
        stock = read_versions(a.stock, option)
        candidate = read_versions(a.candidate, option)
        if stock != candidate:
            raise SystemExit("Version mismatch: " + option)
        comparisons[option] = len(stock)
    metadata = {}
    for field in ("depends", "vermagic", "license"):
        values = [subprocess.check_output(["modinfo", "-F", field, str(path)], text=True).strip()
                  for path in (a.stock, a.candidate)]
        if values[0] != values[1]:
            raise SystemExit("Metadata mismatch: " + field)
        metadata[field] = values[0]
    runtime = json.loads(a.runtime.read_text())
    identities = [hashlib.sha256(path.read_bytes()).hexdigest() for path in (a.stock, a.candidate)]
    if identities != [runtime["stock_sha256"], runtime["candidate_sha256"]]:
        raise SystemExit("Runtime comparison artifact mismatch")
    layout = json.loads(a.layout.read_text()) if a.layout else None
    if layout and (layout["stock_sha256"] != runtime["stock_sha256"]
                   or layout["candidate_sha256"] != runtime["candidate_sha256"]):
        raise SystemExit("Layout comparison artifact mismatch")
    runtime_match = runtime["object_normalized_match"] or bool(layout and layout["layout_match"])
    if not runtime_match and not a.allow_partial:
        raise SystemExit("Normalized runtime sections differ")
    functions = json.loads(a.functions.read_text())
    matching = 0
    for name, item in functions.items():
        x, y = item["stock"], item["candidate"]
        match = bool(x and y and x["raw_sha256"] == y["raw_sha256"]
                     and item["direct_external_branches_match"])
        matching += match
        if not match and not a.allow_partial:
            raise SystemExit("Function bytes differ: " + name)
    providers = json.loads(a.providers.read_text())
    if providers["stock_sha256"] != identities[0]:
        raise SystemExit("Provider comparison artifact mismatch")
    report = {"scope": "Offline comparisons only. No kernel acceptance or device testing.",
              "stock_sha256": providers["stock_sha256"], "candidate_sha256": identities[1],
              "import_versions": comparisons["--show-modversions"],
              "export_versions": comparisons["--show-exports"], "provider_counts": providers["counts"],
              "module_provider_states": providers.get("module_provider_states", {}),
              "matching_function_bytes": matching, "function_count": len(functions),
              "normalized_runtime_match": bool(runtime_match),
              "metadata": metadata, "signed": False}
    if a.allow_partial:
        report.update(candidate_sha256=runtime["candidate_sha256"], state="partial_diagnostic",
                      device_test=False)
    if layout:
        report["section_layout_match"] = runtime["object_normalized_match"]
        report["layout_normalized_match"] = layout["layout_match"]
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
