#!/usr/bin/env python3
"""Index stock module symbol versions without loading modules or accessing a device."""
import argparse
import csv
import hashlib
import json
import os
from collections import defaultdict
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ROW = re.compile(r"^(0x[0-9a-fA-F]+)\s+(\S+)\s*$")


def read_versions(path, option):
    proc = subprocess.run(["modprobe", option, str(path)], capture_output=True,
                          text=True, env={**os.environ, "LC_ALL": "C"})
    if proc.returncode:
        if "No data available" in proc.stderr and not proc.stdout:
            return {}
        raise RuntimeError(f"{option} failed for {path.name}: {proc.stderr.strip()}")
    result = {}
    for line in proc.stdout.splitlines():
        match = ROW.fullmatch(line)
        if not match:
            raise ValueError(f"Unexpected {option} output for {path.name}: {line!r}")
        crc, symbol = match.groups()
        if symbol in result:
            raise ValueError(f"Duplicate symbol {symbol} in {path.name}")
        result[symbol] = f"0x{int(crc, 16):08x}"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modules", type=Path, required=True)
    parser.add_argument("--inventory", type=Path, default=ROOT / "inventory/vendor_dlkm.csv")
    parser.add_argument("--detail", action="append", default=[])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.inventory.open(newline="") as stream:
        inventory = list(csv.DictReader(stream))
    names = {row["file"] for row in inventory}
    if len(names) != len(inventory) or set(args.detail) - names:
        raise ValueError("Duplicate inventory names or unknown detail module")
    exports = defaultdict(list)
    imports = {}
    for row in inventory:
        name = row["file"]
        if Path(name).name != name:
            raise ValueError(f"Invalid module name {name}")
        path = args.modules / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"Stock SHA-256 mismatch: {name}")
        for symbol, crc in read_versions(path, "--show-exports").items():
            exports[symbol].append({"module": name, "crc": crc})
        imports[name] = read_versions(path, "--show-modversions")
    summaries, details = [], {}
    totals = defaultdict(int)
    for row in inventory:
        name = row["file"]
        counts = dict.fromkeys(("matching_module", "conflicting_module",
                                "ambiguous_module", "no_module_export"), 0)
        symbols = {}
        for symbol, crc in sorted(imports[name].items()):
            owners = [entry for entry in exports.get(symbol, []) if entry["module"] != name]
            if not owners:
                state = "no_module_export"
            elif len(owners) > 1:
                state = "ambiguous_module"
            elif owners[0]["crc"] == crc:
                state = "matching_module"
            else:
                state = "conflicting_module"
            counts[state] += 1
            if name in args.detail:
                symbols[symbol] = {"import_crc": crc, "state": state, "module_exports": owners}
        for key, value in counts.items():
            totals[key] += value
        summaries.append({"module": name, "stock_sha256": row["sha256"],
                          "imports": len(imports[name]), **counts})
        if name in args.detail:
            details[name] = symbols
    report = {"scope": "Inventory modules only. No device access. No module export may mean built-in or missing.",
              "module_count": len(inventory), "distinct_export_names": len(exports),
              "totals": dict(totals), "modules": summaries, "details": details}
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"modules": len(inventory), "exports": len(exports), **totals}, sort_keys=True))


if __name__ == "__main__":
    main()
