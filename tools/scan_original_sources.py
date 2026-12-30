#!/usr/bin/env python3
"""Find candidate C definitions in a supplied kernel tree using stock ELF symbols.

This is a lead generator. Matching names do not establish source or ABI equivalence.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

from elftools.elf.elffile import ELFFile

COMMON = {"init_module", "cleanup_module", "readl_relaxed", "writel_relaxed",
          "readl", "writel", "probe", "remove", "suspend", "resume"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tree", required=True, type=Path)
    p.add_argument("--modules", required=True, type=Path)
    p.add_argument("--inventory", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    tree = a.tree.resolve()
    modules = {}
    with a.inventory.open() as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        if row["state"] in ("offline_match", "device_coding_br_live"):
            continue
        path = a.modules / row["file"]
        with path.open("rb") as f:
            elf = ELFFile(f)
            symbols = elf.get_section_by_name(".symtab")
            if not symbols: continue
            names = {s.name for s in symbols.iter_symbols()
                     if s["st_info"]["type"] == "STT_FUNC" and isinstance(s["st_shndx"], int)
                     and s["st_size"] and len(s.name) >= 12 and s.name not in COMMON
                     and not s.name.startswith(("_", "trace_", "perf_", "bpf_"))}
        if names: modules[row["file"]] = names
    all_names = set().union(*modules.values())
    # Pass patterns through stdin so no temporary source file is created.
    proc = subprocess.run(["rg", "--files-with-matches", "--null", "--fixed-strings",
                           "--glob", "*.c", "--glob", "!*.mod.c", "-f", "-", str(tree)],
                          input="\n".join(sorted(all_names)) + "\n", text=True, capture_output=True)
    # rg reads patterns from stdin and therefore cannot also read source text from stdin.
    if proc.returncode not in (0, 1): raise RuntimeError(proc.stderr)
    paths = [Path(s) for s in proc.stdout.split("\0") if s]
    by_name = {}
    define = re.compile(r"(?m)^[ \t]*(?:[A-Za-z_][\w \t*]*[ \t*])?([A-Za-z_]\w*)\s*\([^;{}]*\)\s*\{")
    for path in paths:
        try: data = path.read_bytes()
        except OSError: continue
        text = data.decode("utf-8", errors="replace")
        found = {m[1] for m in define.finditer(text)} & all_names
        for name in found:
            by_name.setdefault(name, set()).add(path)
    result = {}
    for module, names in sorted(modules.items()):
        candidates = set().union(*(by_name.get(name, set()) for name in names))
        scored = []
        for path in candidates:
            matched = sorted(name for name in names if path in by_name.get(name, set()))
            if not matched: continue
            data = path.read_bytes()
            scored.append({"path": str(path.relative_to(tree)), "sha256": hashlib.sha256(data).hexdigest(),
                           "matched": matched, "count": len(matched)})
        if scored:
            result[module] = {"stock_function_names": len(names),
                              "leads": sorted(scored, key=lambda r: (-r["count"], r["path"]))[:10]}
    a.output.write_text(json.dumps({"scope": "supplied tree, C definitions only",
                                    "unverified_leads": result}, indent=2) + "\n")
    print(f"Scanned {len(paths)} matching source files for {len(modules)} modules; {len(result)} have leads")


if __name__ == "__main__":
    main()
