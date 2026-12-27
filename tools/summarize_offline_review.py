#!/usr/bin/env python3
"""Summarize experimental local module builds against extracted originals."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

from compare_ledtrig_functions import inspect

ROOT = Path(__file__).resolve().parents[1]

def versions(path):
    output = subprocess.check_output(["modprobe", "--show-modversions", str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in output.splitlines())}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock-dir", type=Path, required=True)
    parser.add_argument("--build-dir", type=Path, required=True)
    args = parser.parse_args()
    rows = []
    for directory in sorted(p for p in args.build_dir.iterdir() if p.is_dir()):
        name = directory.name
        stock = args.stock_dir / (name + ".ko")
        candidate = directory / "module" / (name + ".ko")
        if not stock.exists():
            continue
        if not candidate.exists():
            log = (directory / "build.log").read_text() if (directory / "build.log").exists() else ""
            missing = re.findall(r'ERROR: modpost: "([^"]+)"', log)
            rows.append({"name": name, "build": "failed", "unresolved_symbols": sorted(set(missing))})
            continue
        old, new = versions(stock), versions(candidate)
        sf, cf = inspect(stock), inspect(candidate)
        matching = sorted(k for k in sf.keys() & cf.keys()
                          if sf[k]["raw_sha256"] == cf[k]["raw_sha256"])
        runtime = json.loads(subprocess.check_output([
            sys.executable, str(ROOT / "tools/compare_module_runtime.py"),
            "--stock", str(stock), "--candidate", str(candidate)], text=True))
        rows.append({
            "name": name, "build": "passed", "stock_version_entries": len(old),
            "candidate_version_entries": len(new), "versions_match": old == new,
            "stock_only_versions": sorted(old.keys() - new.keys()),
            "candidate_only_versions": sorted(new.keys() - old.keys()),
            "different_crcs": sorted(k for k in old.keys() & new.keys() if old[k] != new[k]),
            "stock_functions": len(sf), "candidate_functions": len(cf),
            "matching_function_bytes": len(matching),
            "strict_runtime_match": runtime["match"],
            "object_normalized_match": runtime["object_normalized_match"],
            "different_sections": sorted(k for k, v in runtime["content_sections"].items() if not v),
            "different_relocation_sections": sorted(k for k, v in runtime["sections"].items() if not v["match"]),
        })
    print(json.dumps({"scope": "Offline experimental builds only; no device validation",
                      "results": rows}, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
