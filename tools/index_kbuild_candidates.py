#!/usr/bin/env python3
"""Find direct Kbuild C source leads for inventoried NX809J modules, offline."""
import argparse
import csv
import hashlib
import json
import os
import re
from pathlib import Path


def normalized(value):
    return value.replace("-", "_")


def logical_lines(path):
    try:
        data = path.read_text(errors="replace")
    except OSError:
        return
    for line in re.sub(r"\\\n", " ", data).splitlines():
        yield line.split("#", 1)[0].strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", action="append", required=True, help="NAME=absolute/path")
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--modules", type=Path, required=True, help="Directory of stock .ko files")
    parser.add_argument("--exclude", type=Path, help="Existing reconstructed driver directory")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with args.inventory.open(newline="") as stream:
        inventory = {normalized(Path(row["file"]).stem): row["file"] for row in csv.DictReader(stream)}
    excluded = {normalized(p.name) for p in args.exclude.iterdir() if p.is_dir()} if args.exclude else set()
    roots = dict(item.split("=", 1) for item in args.root)
    results = []
    for label, root_string in roots.items():
        root = Path(root_string).resolve()
        if not root.is_dir():
            parser.error(f"Missing root {root}")
        for directory, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in {".git", "Documentation", "tools", "samples", "out", "build"})
            buildfiles = sorted(set(files) & {"Kbuild", "Makefile"})
            if not buildfiles:
                continue
            base = Path(directory)
            for buildfile in buildfiles:
                for line in logical_lines(base / buildfile):
                    match = re.match(r"^(obj-\$\([^)]+\)|obj-m)\s*[:+]?=\s*(.*)$", line)
                    if not match:
                        continue
                    for token in match.group(2).split():
                        if not re.fullmatch(r"[\w.-]+\.o", token):
                            continue
                        stem = token[:-2]
                        key = normalized(stem)
                        if key not in inventory or key in excluded or not (base / (stem + ".c")).is_file():
                            continue
                        # A same-named C file can coexist with a composite target.
                        composites = [ln for ln in logical_lines(base / buildfile)
                                      if re.match(r"^" + re.escape(stem) + r"-(?:y|objs|\$\([^)]+\))\s*[:+]?=", ln)]
                        source = base / (stem + ".c")
                        stock = args.modules / inventory[key]
                        if not stock.is_file():
                            continue
                        data = source.read_bytes()
                        results.append({
                            "module": inventory[key], "root": label,
                            "source": str(source.relative_to(root)),
                            "kbuild": str((base / buildfile).relative_to(root)),
                            "rule": match.group(1), "composite_rules": composites,
                            "source_sha256": hashlib.sha256(data).hexdigest(),
                            "stock_bytes": stock.stat().st_size,
                            "source_bytes": len(data),
                        })
    results.sort(key=lambda x: (bool(x["composite_rules"]), x["stock_bytes"], x["module"], x["root"], x["source"]))
    report = {
        "scope": "Direct named Kbuild targets with matching C files. Leads only; configuration, composite rules and ABI require review.",
        "roots": roots, "matches": results,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"{len(results)} leads for {len({r['module'] for r in results})} modules")


if __name__ == "__main__":
    main()
