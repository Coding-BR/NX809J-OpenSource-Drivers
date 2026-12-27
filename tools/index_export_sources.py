#!/usr/bin/env python3
"""Find source files exporting symbols present in original NX809J modules."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

EXPORT = re.compile(rb"\bEXPORT_SYMBOL(?:_GPL|_NS|_NS_GPL|_GPL_FUTURE)?\s*\(\s*([A-Za-z_]\w*)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", action="append", required=True, help="NAME=absolute/path")
    parser.add_argument("--modules", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    owners = {}
    for module in sorted(args.modules.glob("*.ko")):
        p = subprocess.run(["modprobe", "--show-exports", str(module)], text=True, capture_output=True)
        if p.returncode and not (not p.stdout and "No data available" in p.stderr):
            raise RuntimeError(p.stderr)
        for line in p.stdout.splitlines():
            _, symbol = line.split()
            owners.setdefault(symbol, set()).add(module.name)
    roots = dict(item.split("=", 1) for item in args.root)
    matches = []
    for label, path in roots.items():
        root = Path(path).resolve()
        if not root.is_dir():
            parser.error(f"Missing root {root}")
        for directory, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in {".git", "Documentation", "tools", "samples", "out", "build"})
            for filename in sorted(files):
                if not filename.endswith((".c", ".h")):
                    continue
                path = Path(directory) / filename
                try:
                    data = path.read_bytes()
                except OSError:
                    continue
                symbols = {s.decode() for s in EXPORT.findall(data)}
                hits = symbols & owners.keys()
                if not hits:
                    continue
                matches.append({
                    "root": label, "path": str(path.relative_to(root)),
                    "sha256": hashlib.sha256(data).hexdigest(),
                    "exports": {symbol: sorted(owners[symbol]) for symbol in sorted(hits)},
                })
    report = {"scope": "Literal EXPORT_SYMBOL macro matches in source files. Leads only, including headers and conditional code.",
              "roots": roots, "matches": matches}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"{len(matches)} source files contain matching exports")


if __name__ == "__main__":
    main()
