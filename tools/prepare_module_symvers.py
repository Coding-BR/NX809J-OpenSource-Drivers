#!/usr/bin/env python3
"""Annotate diagnostic symbol ownership for local Kbuild dependency metadata."""
import argparse
from pathlib import Path
import subprocess

from collect_qcom_logging_ownership import load_ownership_evidence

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
p.add_argument("--inferred", action="append", default=[], metavar="SYMBOL=NAME",
               help="Ownership inferred from original dependency metadata; review separately")
p.add_argument("--observed-logging-evidence", type=Path,
               help="Read-only NX809J ownership evidence for logging symbols")
a = p.parse_args()
excluded = exports(a.exclude)
owners = {}
for item in a.provider:
    name, path = item.split("=", 1)
    for symbol, crc in exports(Path(path)).items():
        if symbol in owners:
            raise ValueError("Duplicate provider: " + symbol)
        owners[symbol] = (name, crc)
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
seen = set()
output = []
for line in a.input.read_text().splitlines():
    fields = line.split("\t")
    if len(fields) >= 3:
        symbol = fields[1]
        if symbol in excluded:
            continue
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
a.output.write_text("\n".join(output) + "\n")
