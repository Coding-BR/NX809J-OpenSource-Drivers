#!/usr/bin/env python3
"""Compare ordinary and stable gendwarfksyms CRCs with collected device CRCs."""
import argparse
import json
from pathlib import Path
import re
import subprocess


def run(command, **kwargs):
    return subprocess.run(command, check=True, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, **kwargs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--object", required=True, type=Path)
    parser.add_argument("--gendwarfksyms", required=True, type=Path)
    parser.add_argument("--stock-report", required=True, type=Path)
    args = parser.parse_args()
    stock = json.loads(args.stock_report.read_text())["exports"]
    symbols = re.findall(r"\b__export_symbol_(\w+)$", run(["nm", str(args.object)]).stdout,
                         flags=re.MULTILINE)
    if not symbols:
        parser.error("No exported symbols found in object")
    results = {}
    for mode, flags in (("default", []), ("stable", ["--stable"])):
        proc = run([str(args.gendwarfksyms), *flags, str(args.object)],
                   input="\n".join(symbols) + "\n")
        versions = dict(re.findall(r"^#SYMVER (\w+) (0x[0-9a-fA-F]+)$",
                                   proc.stdout + proc.stderr, flags=re.MULTILINE))
        if set(versions) != set(symbols):
            raise ValueError("gendwarfksyms did not return every requested symbol")
        matches = sorted(n for n, crc in versions.items()
                         if n in stock and crc.lower() == stock[n]["file_crc"].lower())
        results[mode] = {"matching_count": len(matches), "matching_symbols": matches,
                         "versions": versions}
    print(json.dumps({"export_count": len(symbols), "results": results,
                      "note": "Diagnostic calculation only; no CRCs are overridden."}, indent=2))


if __name__ == "__main__":
    main()
