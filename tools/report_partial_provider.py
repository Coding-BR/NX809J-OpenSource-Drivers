#!/usr/bin/env python3
"""Report function and export comparisons for a partial Kbuild provider."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from audit_stock_provider_abis import read_versions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "object", "symvers"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    comparator = Path(__file__).with_name("compare_ledtrig_functions.py")
    functions = json.loads(subprocess.check_output([
        sys.executable, str(comparator), "--stock", str(args.stock),
        "--candidate", str(args.object)
    ], text=True))
    originals = {name: item for name, item in functions.items() if item["stock"]}
    mismatches = [name for name, item in originals.items()
                  if not item["candidate"] or
                  item["stock"]["raw_sha256"] != item["candidate"]["raw_sha256"] or
                  not item["direct_external_branches_match"]]
    stock_exports = read_versions(args.stock, "--show-exports")
    exports = {fields[1]: fields[0] for line in args.symvers.read_text().splitlines()
               if len(fields := line.split()) >= 4}
    different = {name: {"stock": crc, "compiled": exports.get(name)}
                 for name, crc in stock_exports.items() if exports.get(name) != crc}
    verified = {name: {"crc": crc, "function_sha256": functions[name]["stock"]["raw_sha256"]}
                for name, crc in stock_exports.items()
                if name not in different and name in originals and name not in mismatches}
    print(json.dumps({
        "scope": "Partial provider. Function bytes and direct external branches are compared. "
                 "Export CRCs alone do not verify data or remaining implementation.",
        "stock_function_count": len(originals),
        "matching_functions": len(originals) - len(mismatches),
        "mismatching_functions": sorted(mismatches),
        "stock_export_count": len(stock_exports),
        "matching_export_crcs": len(stock_exports) - len(different),
        "export_crc_mismatches": different,
        "verified_function_exports": verified,
        "other_export_names": sorted(set(stock_exports) - set(verified)),
        "device_tested": False,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
