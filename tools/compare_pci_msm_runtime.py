#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare PCIe runtime sections across function and record ordering changes."""
import argparse
import hashlib
import json
from pathlib import Path

from compare_all_function_symbols import inspect as function_symbols
from compare_coresight_tmc_runtime import elf_details
from compare_icnss2_runtime import Image
from compare_module_runtime import compare_codetag_lines, compare_contents, inspect as relocations


def compare(stock, candidate):
    a, b = Image(stock), Image(candidate)
    da, db = elf_details(stock), elf_details(candidate)
    checks = {"function_bytes": function_symbols(stock) == function_symbols(candidate)}
    checks.update({"code_" + key: da[key] == db[key] for key in da})
    for section in (".rodata", ".data", ".bss", ".data..percpu"):
        checks["objects_" + section] = a.objects(section) == b.objects(section)
    for section in (".text", ".init.text", ".exit.text", ".rodata", ".data", ".codetag.alloc_tags"):
        checks["references_" + section] = a.references(section) == b.references(section)
    checks["jump_records"] = a.records("__jump_table", 16) == b.records("__jump_table", 16)
    tags = compare_codetag_lines(stock, candidate)
    checks["allocation_tags"] = tags["match"]
    ra, rb = relocations(stock), relocations(candidate)
    normalized_relocs = {".rela.text", ".rela.init.text", ".rela.exit.text", ".rela.rodata",
                         ".rela.data", ".rela__jump_table", ".rela.codetag.alloc_tags",
                         ".rela.altinstructions", ".rela.init.eh_frame"}
    checks.update({"relocations_" + name: ra[name] == rb[name] for name in ra
                   if name not in normalized_relocs})
    contents = compare_contents(stock, candidate)
    normalized_content = {".text", ".rodata", ".rodata.str1.1", ".data", ".bss",
                          ".init.eh_frame", ".altinstructions", ".codetag.alloc_tags"}
    checks.update({"section_" + name: same for name, same in contents.items()
                   if name not in normalized_content})
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    return {"match": all(checks.values()), "checks": dict(sorted(checks.items())),
            "allocation_tag_line_differences": tags.get("line_differences", []),
            "stock_sha256": sha(stock), "candidate_sha256": sha(candidate),
            "scope": "Selected allocated runtime sections, symbol-relative references, "
                     "named function bodies, alternative and unwind records. "
                     "Build metadata, BTF and hardware behavior are excluded."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    report = compare(args.stock, args.candidate)
    print(json.dumps(report, indent=2, sort_keys=True))
    if not report["match"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
