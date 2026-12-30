#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Register an existing pinned boot candidate for strict, offline source comparison.

The earlier import-provider report supplies the proposed Kbuild translation units.
The diagnostic rebuilds and checks every CRC independently.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from collections import defaultdict

from elftools.elf.elffile import ELFFile

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def versions(path, option):
    result = subprocess.run(["modprobe", option, str(path)], text=True, capture_output=True)
    if result.returncode and "No data available" not in result.stderr:
        raise RuntimeError(result.stderr)
    return {name: crc for crc, name in (line.split() for line in result.stdout.splitlines())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("module")
    parser.add_argument("--kernel-source", type=Path, required=True)
    parser.add_argument("--stock-directory", type=Path, required=True)
    args = parser.parse_args()
    name = args.module
    manifest = json.loads((ROOT / "references/nx809j-boot-candidates" / (name + ".json")).read_text())
    imports_report = json.loads((ROOT / "validation" / ("boot-" + name + "-import-providers.json")).read_text())
    stock = args.stock_directory / (name + ".ko")
    previous = json.loads((ROOT / "validation" / ("boot-" + name + "-candidate.json")).read_text())
    if previous["stock_sha256"] != sha(stock):
        raise SystemExit("Stock does not match the earlier comparison")
    imports = versions(stock, "--show-modversions")
    exports = versions(stock, "--show-exports")
    if manifest.get("stock_sha256") and manifest["stock_sha256"] != sha(stock):
        raise SystemExit("Stock hash mismatch")
    records = imports_report["imports"]
    if set(records) != set(imports) or any(records[k]["crc"] != v for k, v in imports.items()):
        raise SystemExit("Import evidence does not match stock")
    kernel_symbols = defaultdict(dict)
    owners = {}
    for symbol, item in records.items():
        if item["state"] == "source_built_kernel":
            kernel_symbols[item["source"]][symbol] = item["crc"]
        elif item["state"] == "source_built_module_export":
            owners[symbol] = item["provider"]
        else:
            raise SystemExit("Unverified import: " + symbol)
    dependencies = set(filter(None, subprocess.check_output(
        ["modinfo", "-F", "depends", str(stock)], text=True).strip().split(",")))
    if dependencies != set(manifest.get("module_providers", {})) or not set(owners.values()) <= dependencies:
        raise SystemExit("Dependency evidence mismatch")
    kernel_entries = []
    for path, symbols in sorted(kernel_symbols.items()):
        relative = Path(path)
        if relative.is_absolute() or ".." in relative.parts:
            raise SystemExit("Invalid kernel path")
        kernel_entries.append({"kernel_path": path, "sha256": sha(args.kernel_source / path),
                               "symbols": symbols, "build_target": str(relative.with_suffix(".o"))})
    sources = [{"path": e["local_path"], "target": e["kernel_path"], "sha256": e["sha256"]}
               for e in manifest["sources"]]
    makefile = manifest["makefile"]
    sources.append({"path": makefile, "target": "Makefile", "sha256": sha(ROOT / makefile)})
    for entry in sources:
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise SystemExit("Source hash mismatch: " + entry["path"])
    functions, data = [], []
    with stock.open("rb") as stream:
        symbols = ELFFile(stream).get_section_by_name(".symtab")
        for symbol in exports:
            found = symbols.get_symbol_by_name(symbol)
            if not found:
                raise SystemExit("Missing exported symbol: " + symbol)
            kind = found[0]["st_info"]["type"]
            (data if kind == "STT_OBJECT" else functions).append(symbol)
    reference = ROOT / "references" / ("nx809j-" + name.replace("_", "-") + "-source-abi")
    reference.mkdir(exist_ok=False)
    write(reference / "sources.json", sources)
    write(reference / "kernel-providers.json", kernel_entries)
    config = {"stock_sha256": sha(stock), "macro_prefix": "../soc-repo", "extra_imports": [],
              "kcfi_symbols": sorted(functions), "data_exports": sorted(data),
              "report_exports": True, "verify_dependencies": True, "require_source_match": True,
              "required_clang_build": "12833971",
              "scope": "Pinned boot source and source-generated kernel and module CRCs. Offline only."}
    for key in ("source_replacements", "included_kernel_sources"):
        if manifest.get(key):
            config[key] = manifest[key]
    if manifest.get("donor_sources"):
        evidence = []
        for entry in manifest["donor_sources"]:
            if sha(ROOT / entry["local_path"]) != entry["sha256"]:
                raise SystemExit("Donor source hash mismatch: " + entry["local_path"])
            evidence.append({"path": entry["local_path"], "sha256": entry["sha256"]})
        config["evidence"] = evidence
    if dependencies:
        config["provider_symbols"] = owners
        config["source_providers"] = [
            {"module": owner, "reference": "nx809j-" + owner.replace("_", "-") + "-source-abi"}
            for owner in sorted(dependencies)]
    write(reference / "diagnostic.json", config)
    print(name, len(sources), len(imports), len(exports), sorted(dependencies))


if __name__ == "__main__":
    main()
