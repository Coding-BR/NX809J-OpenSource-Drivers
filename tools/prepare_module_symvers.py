#!/usr/bin/env python3
"""Annotate diagnostic symbol ownership for local Kbuild dependency metadata."""
import argparse
import json
import subprocess
from pathlib import Path
import subprocess

from collect_qcom_logging_ownership import load_ownership_evidence
from audit_stock_provider_abis import read_versions

def exports(path):
    result = subprocess.run(["modprobe", "--show-exports", str(path)], text=True, capture_output=True)
    if result.returncode and "No data available" not in result.stderr:
        raise ValueError(result.stderr)
    return {name: crc for crc, name in (line.split() for line in result.stdout.splitlines())}

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--input", type=Path, required=True)
p.add_argument("--output", type=Path, required=True)
p.add_argument("--exclude", type=Path, required=True, help="Original module being rebuilt")
p.add_argument("--provider", action="append", default=[], metavar="NAME=KO")
p.add_argument("--compiled-provider", action="append", default=[], metavar="NAME=FILE",
               help="Kbuild #SYMVER output from a locally compiled provider object")
p.add_argument("--inferred", action="append", default=[], metavar="SYMBOL=NAME",
               help="Ownership inferred from original dependency metadata; review separately")
p.add_argument("--observed-logging-evidence", type=Path,
               help="Read-only NX809J ownership evidence for logging symbols")
p.add_argument("--observed-pci-evidence", type=Path,
               help="Audited PCIe provider ownership and source-built CRCs")
p.add_argument("--source-verified", type=Path, action="append", default=[],
               help="Source-built kernel provider comparison report")
a = p.parse_args()
excluded = exports(a.exclude)
owners = {}
for item in a.provider:
    name, path = item.split("=", 1)
    for symbol, crc in exports(Path(path)).items():
        if symbol in excluded:
            raise ValueError("Provider overlaps excluded module: " + symbol)
        if symbol in owners:
            raise ValueError("Duplicate provider: " + symbol)
        owners[symbol] = (name, crc)
compiled_symbols = set()
for item in a.compiled_provider:
    name, path = item.split("=", 1)
    for line in Path(path).read_text().splitlines():
        fields = line.split()
        if len(fields) != 3 or fields[0] != "#SYMVER" or not fields[2].startswith("0x"):
            raise ValueError("Invalid compiled symbol version: " + line)
        _, symbol, crc = fields
        if symbol in owners:
            raise ValueError("Duplicate provider: " + symbol)
        owners[symbol] = (name, f"0x{int(crc, 16):08x}")
        compiled_symbols.add(symbol)
for item in a.inferred:
    symbol, name = item.split("=", 1)
    if symbol in owners:
        raise ValueError("Duplicate provider: " + symbol)
    owners[symbol] = (name, None)
if a.observed_logging_evidence:
    evidence = load_ownership_evidence(a.observed_logging_evidence)
    for symbol, record in evidence["symbols"].items():
        if symbol in owners:
            raise ValueError("Duplicate provider: " + symbol)
        owners[symbol] = (record["provider"], None)
pci_symbols = set()
if a.observed_pci_evidence:
    from audit_pci_provider_ownership import build
    evidence = json.loads(a.observed_pci_evidence.read_text())
    if evidence != build():
        raise ValueError("PCIe provider evidence is stale")
    target_imports = read_versions(a.exclude, "--show-modversions")
    dependency_names = subprocess.check_output(
        ["modinfo", "-F", "depends", str(a.exclude)], text=True).strip().split(",")
    canonical = {name.replace("-", "_"): name for name in dependency_names}
    for symbol, record in evidence["symbols"].items():
        if record["provider"] not in canonical:
            raise ValueError("PCIe provider absent from stock dependencies: " + symbol)
        if target_imports.get(symbol) != record["crc"]:
            raise ValueError("PCIe import differs for " + symbol)
        if symbol in owners:
            name, crc = owners[symbol]
            if name.replace("-", "_") != record["provider"] or crc != record["crc"]:
                raise ValueError("Conflicting PCIe provider: " + symbol)
        else:
            owners[symbol] = (canonical[record["provider"]], record["crc"])
        pci_symbols.add(symbol)
seen = set()
source_versions = {}
for report_path in a.source_verified:
    report = json.loads(report_path.read_text())
    target_imports = read_versions(a.exclude, "--show-modversions")
    matched = 0
    for symbol, item in report["symbols"].items():
        if symbol in target_imports and item["compiled_crc"] == target_imports[symbol]:
            if symbol in source_versions and source_versions[symbol] != item["compiled_crc"]:
                raise ValueError("Conflicting source-built versions for " + symbol)
            source_versions[symbol] = item["compiled_crc"]
            matched += 1
    if not matched:
        raise ValueError("No matching source-built versions for target: " + str(report_path))
source_seen = set()
output = []
for line in a.input.read_text().splitlines():
    fields = line.split("\t")
    if len(fields) >= 3:
        symbol = fields[1]
        if symbol in excluded:
            continue
        if symbol in source_versions:
            if fields[0] != source_versions[symbol]:
                raise ValueError("Source-built CRC differs for " + symbol)
            fields[0] = source_versions[symbol]
            source_seen.add(symbol)
        if symbol in owners:
            name, crc = owners[symbol]
            if crc is not None and fields[0] != crc:
                raise ValueError("CRC differs for " + symbol)
            fields[2] = name
            seen.add(symbol)
    output.append("\t".join(fields))
if a.observed_logging_evidence:
    for symbol in evidence["symbols"]:
        if symbol not in seen:
            raise ValueError("Observed symbol absent from diagnostic table: " + symbol)
for item in a.inferred:
    if item.split("=", 1)[0] not in seen:
        raise ValueError("Inferred symbol absent from diagnostic table: " + item)
for symbol in compiled_symbols | pci_symbols:
    if symbol not in seen:
        raise ValueError("Provider symbol absent from diagnostic table: " + symbol)
if source_seen != set(source_versions):
    raise ValueError("Source-built versions missing from diagnostic table: " +
                     ", ".join(sorted(set(source_versions) - source_seen)))
if a.source_verified:
    print(f"Source-built versions matched: {len(source_seen)}")
a.output.write_text("\n".join(output) + "\n")
