#!/usr/bin/env python3
"""Restore NX809J modpost provider names from read-only device observations."""
import argparse
import hashlib
import json
from pathlib import Path

REFERENCE = Path(__file__).resolve().parents[1] / "references/oneplus-sm8850-recovery/device-reference.json"


def prepare(source, stock, dest):
    record = json.loads(REFERENCE.read_text())
    thermal = record["modules"]["qti_dynamic_hw_trip"]
    if hashlib.sha256(stock.read_bytes()).hexdigest() != thermal["installed_sha256"]:
        raise ValueError("Unrecognized thermal module. Recheck its provider mapping first.")
    providers = record["thermal_symbol_providers"]
    if set(providers.values()) != set(thermal["providers"]):
        raise ValueError("Provider list differs from the running reference")
    kinds = {"__ksymtab_gpl": "EXPORT_SYMBOL_GPL", "__ksymtab": "EXPORT_SYMBOL"}
    lines, seen = [], set()
    for line in source.read_text().splitlines(keepends=True):
        fields = line.rstrip("\n").split("\t")
        if len(fields) >= 2 and fields[1] in providers:
            symbol = fields[1]
            owner = providers[symbol]
            if len(fields) < 4 or symbol in seen or Path(fields[2]).name not in ("vmlinux", owner):
                raise ValueError(f"Invalid or conflicting provider for {symbol}")
            seen.add(symbol)
            # Preserve the input CRC and namespace. Only provenance and class change.
            fields[2] = owner
            fields[3] = kinds[record["thermal_provider_export_sections"][owner]]
            line = "\t".join(fields) + "\n"
        lines.append(line)
    if seen != set(providers):
        raise ValueError(f"Missing symbols: {sorted(set(providers) - seen)}")
    with dest.open("x") as output:
        output.writelines(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "stock", "dest"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    prepare(args.source, args.stock, args.dest)
