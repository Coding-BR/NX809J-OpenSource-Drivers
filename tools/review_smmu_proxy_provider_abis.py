#!/usr/bin/env python3
"""Compare SMMU proxy imports with source-built and stock provider versions."""
import argparse
import hashlib
import json
from pathlib import Path
from audit_stock_provider_abis import read_versions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--smcinvoke", type=Path, required=True)
    parser.add_argument("--source-report", type=Path, action="append", required=True)
    parser.add_argument("--stock-provider-evidence", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    stock = read_versions(args.stock, "--show-modversions")
    candidate = read_versions(args.candidate, "--show-modversions")
    provider = read_versions(args.smcinvoke, "--show-exports")
    sources = {}
    for path in args.source_report:
        for symbol, item in json.loads(path.read_text())["symbols"].items():
            if symbol in sources and sources[symbol]["compiled_crc"] != item["compiled_crc"]:
                raise SystemExit("Conflicting source-built CRC: " + symbol)
            sources[symbol] = item
    if stock != candidate:
        raise SystemExit("Candidate import versions differ from stock")
    observed = {}
    if args.stock_provider_evidence:
        evidence = json.loads(args.stock_provider_evidence.read_text())
        if evidence["stock_sha256"] != hashlib.sha256(args.stock.read_bytes()).hexdigest():
            raise SystemExit("Stock evidence SHA-256 mismatch")
        observed = evidence["symbols"]
        for symbol, item in observed.items():
            if stock.get(symbol) != item["crc"] or sources.get(symbol, {}).get("compiled_crc") != item["crc"]:
                raise SystemExit("Stock evidence CRC mismatch: " + symbol)
    records = {}
    for symbol, crc in sorted(stock.items()):
        if symbol in sources:
            compiled = sources[symbol]
            if compiled["compiled_crc"] != crc:
                raise SystemExit("Source-built CRC mismatch: " + symbol)
            state = compiled.get("kind", "source_built_kernel")
            if state not in ("source_built_kernel", "source_built_vendor"):
                raise SystemExit("Unknown source provider kind: " + state)
            source = compiled["source"]
        elif symbol in provider:
            if provider[symbol] != crc:
                raise SystemExit("Stock provider CRC mismatch: " + symbol)
            state = "stock_smcinvoke"
            source = "smcinvoke_dlkm"
        else:
            state = "unverified_provider"
            source = None
        records[symbol] = {"crc": crc, "state": state, "source": source}
        if symbol in observed:
            records[symbol]["stock_provider"] = observed[symbol]["provider"]
    counts = {state: sum(r["state"] == state for r in records.values())
              for state in ("source_built_kernel", "source_built_vendor",
                            "stock_smcinvoke", "unverified_provider")}
    report = {
        "scope": "Static import CRC comparison only; no device validation",
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "smcinvoke_sha256": hashlib.sha256(args.smcinvoke.read_bytes()).hexdigest(),
        "candidate_imports_match_stock": True,
        "counts": counts,
        "imports": records,
    }
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
