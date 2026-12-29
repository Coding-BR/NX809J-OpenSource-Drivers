#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare CNSS2 runtime sections, resolving local references and diagnostic lines."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

from compare_cnss2_functions import inspect as functions
from compare_coresight_tmc_runtime import elf_details
from compare_icnss2_runtime import Image
from compare_module_runtime import compare_codetag_lines, compare_contents, inspect as relocations

FORTIFY = re.compile(
    rb'field "req->shadow_reg_v3" at ../vendor/qcom/opensource/wlan/platform/cnss2/qmi.c:[0-9]+')


def diagnostic_string(value):
    return value.rsplit(b":", 1)[0] + b":<source-line>" if FORTIFY.fullmatch(value) else value


def normalize_reference(value):
    if isinstance(value, tuple):
        if len(value) == 2 and value[0] == "string":
            return "string", diagnostic_string(bytes.fromhex(value[1])).hex()
        return tuple(normalize_reference(item) for item in value)
    return value


def normalize_references(rows):
    result = Counter()
    for key, count in rows.items():
        result[normalize_reference(key)] += count
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--report-only", action="store_true")
    args = parser.parse_args()
    a, b = Image(args.stock), Image(args.candidate)
    da, db = elf_details(args.stock), elf_details(args.candidate)
    da["strings"] = Counter(diagnostic_string(s) for s, n in da["strings"].items() for _ in range(n))
    db["strings"] = Counter(diagnostic_string(s) for s, n in db["strings"].items() for _ in range(n))
    checks = {"normalized_function_bodies": functions(args.stock) == functions(args.candidate),
              **{key: da[key] == db[key] for key in da}}
    for section in (".rodata", ".data", ".bss", ".data..percpu"):
        checks["objects:" + section] = a.objects(section) == b.objects(section)
    for section in (".text", ".rodata", ".data"):
        checks["references:" + section] = (
            normalize_references(a.references(section)) == normalize_references(b.references(section)))
    for section, width in (("__bug_table", 12), ("__ksymtab", 12), ("__jump_table", 16)):
        checks["records:" + section] = a.records(section, width) == b.records(section, width)
    ra, rb = relocations(args.stock), relocations(args.candidate)
    # These sections are compared by record or by symbol rather than file order.
    resolved = {".rela.text", ".rela.rodata", ".rela.altinstructions",
                ".rela.init.eh_frame", ".rela__jump_table"}
    for section in ra:
        if section not in resolved:
            checks["relocations:" + section] = ra[section] == rb[section]
    contents = compare_contents(args.stock, args.candidate)
    special = {".text", ".rodata", ".rodata.str1.1", ".data", ".bss", ".init.eh_frame",
               ".altinstructions", ".codetag.alloc_tags"}
    for section, match in contents.items():
        if section not in special:
            checks["section:" + section] = match
    tags = compare_codetag_lines(args.stock, args.candidate)
    checks["allocation_tags"] = tags["match"]
    normalized = special | {"__bug_table", "__ksymtab", "__jump_table", ".data..percpu",
                            "__versions", "__version_ext_names", "__version_ext_crcs",
                            ".modinfo", ".note.gnu.build-id"}
    allocated = lambda image: {name: (size, flags, data) for name, size, flags, data
                               in image.sections.values() if flags & 2}
    aa, bb = allocated(a), allocated(b)
    checks["allocated_section_names"] = aa.keys() == bb.keys()
    for name in sorted((aa.keys() & bb.keys()) - normalized):
        checks["allocated:" + name] = aa[name] == bb[name]
    la, lb = a.bug_lines(), b.bug_lines()
    checks["bug_line_locations"] = la.keys() == lb.keys()
    lines = [{"location": repr(k[0]), "stock": la[k], "candidate": lb[k]}
             for k in sorted(la.keys() & lb.keys(), key=repr) if la[k] != lb[k]]
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    report = {"match": all(checks.values()), "checks": checks, "bug_line_differences": lines,
              "allocation_tag_line_differences": tags.get("line_differences", []),
              "stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate)}
    print(json.dumps(report, indent=2))
    if not report["match"] and not args.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
