#!/usr/bin/env python3
"""Verify a local boot-module candidate against its original module."""
import argparse
import json
from pathlib import Path
import subprocess
from audit_stock_provider_abis import read_versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "runtime", "functions", "providers", "output"):
        p.add_argument("--" + name, type=Path, required=True)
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
    if not runtime["object_normalized_match"]:
        raise SystemExit("Normalized runtime sections differ")
    functions = json.loads(a.functions.read_text())
    for name, item in functions.items():
        x, y = item["stock"], item["candidate"]
        if not x or not y or x["raw_sha256"] != y["raw_sha256"]:
            raise SystemExit("Function bytes differ: " + name)
    providers = json.loads(a.providers.read_text())
    report = {"scope": "Offline comparisons only. No kernel acceptance or device testing.",
              "stock_sha256": providers["stock_sha256"], "import_versions": comparisons["--show-modversions"],
              "export_versions": comparisons["--show-exports"], "provider_counts": providers["counts"],
              "module_provider_states": providers.get("module_provider_states", {}),
              "matching_function_bytes": len(functions), "normalized_runtime_match": True,
              "metadata": metadata, "signed": False}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
