#!/usr/bin/env python3
"""Generate CRCs from built generic kernel objects and compare with the SMMU module."""
import argparse
import json
from pathlib import Path
import subprocess
from audit_stock_provider_abis import ROOT, read_versions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kernel-out", type=Path, required=True)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads((ROOT / "references/nx809j-smmu-generic-providers/sources.json").read_text())
    imports = read_versions(args.stock, "--show-modversions")
    generator = args.kernel_out / "scripts/gendwarfksyms/gendwarfksyms"
    symbols = {}
    for item in manifest:
        symbol = item["symbol"]
        path = Path(item["kernel_path"])
        # Kbuild emits a C type-probe object for assembly exports.
        suffix = ".gendwarfksyms.o" if path.suffix == ".S" else ".o"
        obj = args.kernel_out / path.with_suffix(suffix)
        proc = subprocess.run([str(generator), "-s", str(obj)], input=symbol + "\n",
                              capture_output=True, text=True, check=True)
        tag, name, crc = proc.stdout.strip().split()
        crc = f"0x{int(crc, 16):08x}"
        if tag != "#SYMVER" or name != symbol or imports.get(symbol) != crc:
            raise SystemExit("CRC mismatch: " + symbol + ": " + proc.stdout.strip())
        symbols[symbol] = {"compiled_crc": crc, "source": item["kernel_path"]}
    report = {"scope": "Generic source-built CRCs compared with stock SMMU proxy imports",
              "symbols": symbols}
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Matched {len(symbols)} generic kernel CRCs")


if __name__ == "__main__":
    main()
