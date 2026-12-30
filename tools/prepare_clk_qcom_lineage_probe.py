#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Prepare the two offline clk-qcom lineage source experiments."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
LINEAGE = ROOT / "references/nx809j-clock-lineage-review"


def checked(entry, field):
    path = ROOT / entry[field]
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError("Source hash mismatch: " + str(path))
    return path


def function(source, name):
    match = re.search(r"(?m)^(?:static )?(?:int|void|bool) " + re.escape(name)
                      + r"\([^;]*?\)\s*\{", source)
    if not match:
        raise ValueError("Function not found: " + name)
    end, depth = match.end(), 1
    while depth:
        if source[end] == "{":
            depth += 1
        elif source[end] == "}":
            depth -= 1
        end += 1
    return source[match.start():end]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module-directory", type=Path, required=True)
    parser.add_argument("--variant", choices=("targeted-toggle", "targeted-toggle-map"), required=True)
    args = parser.parse_args()
    manifest = json.loads((ROOT / "references/nx809j-partial-candidates/clk-qcom.json").read_text())
    lineage = {Path(e["path"]).name: checked(e, "path")
               for e in json.loads((LINEAGE / "sources.json").read_text())}
    for entry in manifest["donor_sources"]:
        checked(entry, "local_path")
    output = args.module_directory
    for entry in manifest["sources"]:
        source = checked(entry, "local_path")
        target = output / entry["kernel_path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists() or target.read_bytes() != source.read_bytes():
            shutil.copyfile(source, target)
    for entry in manifest["source_replacements"]:
        path = output / entry["kernel_path"]
        before, after = entry["before"].encode(), entry["after"].encode()
        data = path.read_bytes()
        if data.count(before) != 1:
            raise ValueError("Replacement mismatch: " + str(path))
        path.write_bytes(data.replace(before, after))
    gdsc = output / "drivers/clk/qcom/gdsc.c"
    source = gdsc.read_text()
    old = function(source, "gdsc_toggle_logic")
    new = function(lineage["gdsc.c"].read_text(), "gdsc_toggle_logic")
    new = new.replace("gdsc_genpd_print_regs(NULL, sc)", "gdsc_genpd_print_regs(sc)")
    if source.count(old) != 1:
        raise ValueError("Ambiguous GDSC function")
    gdsc.write_text(source.replace(old, new))
    if args.variant == "targeted-toggle-map":
        debug = output / "drivers/clk/qcom/clk-debug.c"
        source = debug.read_text()
        old = function(source, "map_debug_bases")
        new = function(lineage["clk-debug.c"].read_text(), "map_debug_bases")
        if source.count(old) != 1:
            raise ValueError("Ambiguous debug function")
        debug.write_text(source.replace(old, new))
    shutil.copyfile(ROOT / manifest["makefile"], output / "Makefile")


if __name__ == "__main__":
    main()
