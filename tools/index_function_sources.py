#!/usr/bin/env python3
"""Rank source leads by rare function names found in original ARM64 modules."""
import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
from elftools.elf.elffile import ELFFile

CALL = re.compile(rb"\b([A-Za-z_][A-Za-z_0-9]{7,})\s*\(")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", action="append", required=True, help="NAME=absolute/path")
    p.add_argument("--modules", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    owners = defaultdict(set)
    totals = {}
    for path in sorted(args.modules.glob("*.ko")):
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            symtab = elf.get_section_by_name(".symtab")
            if not symtab:
                continue
            names = {s.name for s in symtab.iter_symbols()
                     if s["st_info"]["type"] == "STT_FUNC" and isinstance(s["st_shndx"], int)
                     and s["st_size"] and re.fullmatch(r"[A-Za-z_]\w{7,}", s.name)}
        totals[path.name] = len(names)
        for name in names:
            owners[name.encode()].add(path.name)
    rare = {name: modules for name, modules in owners.items() if len(modules) <= 3}
    roots = dict(item.split("=", 1) for item in args.root)
    matches = defaultdict(list)
    for label, root_string in roots.items():
        root = Path(root_string).resolve()
        for directory, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in {".git", "Documentation", "tools", "samples", "out", "build"})
            for filename in sorted(files):
                if not filename.endswith(".c"):
                    continue
                path = Path(directory) / filename
                try:
                    data = path.read_bytes()
                except OSError:
                    continue
                hits = set(CALL.findall(data)) & rare.keys()
                by_module = defaultdict(list)
                for name in hits:
                    for module in rare[name]:
                        by_module[module].append(name.decode())
                for module, names in by_module.items():
                    if len(names) < 2:
                        continue
                    matches[module].append({"root": label, "path": str(path.relative_to(root)),
                        "names": sorted(names), "matched": len(names), "stock_named_functions": totals[module],
                        "sha256": hashlib.sha256(data).hexdigest()})
    ranked = {module: sorted(items, key=lambda x: (-x["matched"], x["root"], x["path"]))[:5]
              for module, items in sorted(matches.items())}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"scope": "Name occurrences include calls and declarations. Rare names may yield false leads.",
                                      "matches": ranked}, indent=2, sort_keys=True) + "\n")
    print(f"{len(ranked)} modules have source leads")
if __name__ == "__main__":
    main()
