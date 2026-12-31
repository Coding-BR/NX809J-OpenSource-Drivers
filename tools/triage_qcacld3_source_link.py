#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Classify QCACLD3 source-link differences for further review."""
import argparse
import ast
from collections import Counter
import json
from pathlib import Path
import re
import struct

from classify_qcacld_differences import read
from compare_qcacld3_relocations import digest, read_elf
from triage_qcacld3_instruction_fields import field


def reference_kind(a, b):
    if a[:2] != b[:2]:
        return "different_position_or_type"
    x, y = ast.literal_eval(a[2]), ast.literal_eval(b[2])
    if x[0] == y[0] == "literal":
        if b"/vendor/qcom/" in x[1] and b"/vendor/qcom/" in y[1]:
            return "source_path_literal"
        return "other_literal"
    if x[0] == y[0] == "named" and x[1] == y[1] and x[3:] == y[3:]:
        if re.sub(r"\.\d+$", "", x[2]) == re.sub(r"\.\d+$", "", y[2]):
            return "numbered_symbol"
    if x[0] == y[0] == "unresolved":
        return "anonymous_target"
    return "other_target"


def triage(stock, candidate, report, names):
    if (digest(stock), digest(candidate)) != (report["stock_sha256"], report["candidate_sha256"]):
        raise ValueError("Comparison hashes do not match the supplied modules")
    if len(set(names)) != report["nonmatching_or_unresolved_names"]:
        raise ValueError("Unexpected difference list")
    a, b = read_elf(stock, names), read_elf(candidate, names)
    _, old = read(stock)
    _, new = read(candidate)
    groups, fields, refs = {}, Counter(), Counter()
    for name in names:
        x, y = a["explanations"].get(name, []), b["explanations"].get(name, [])
        ox, ny = old.get(name, []), new.get(name, [])
        if len(x) != 1 or len(y) != 1 or len(ox) != 1 or len(ny) != 1:
            category = "ambiguous_or_missing"
        elif x[0][0] != y[0][0]:
            category = "normalized_bytes_differ"
            u, v = ox[0][0], ny[0][0]
            if len(u) == len(v) and len(u) % 4 == 0:
                fields.update(field(i[0], j[0]) for i, j in
                              zip(struct.iter_unpack("<I", u), struct.iter_unpack("<I", v)) if i != j)
        elif len(x[0][1]) != len(y[0][1]):
            category = "reference_count_differ"
        else:
            changes = [(i, j) for i, j in zip(x[0][1], y[0][1]) if i != j]
            kinds = [reference_kind(i, j) for i, j in changes]
            refs.update(kinds)
            if not changes:
                category = "same_references_unresolved"
            elif all(i[:2] == j[:2] and
                     ast.literal_eval(i[2])[:2] == ast.literal_eval(j[2])[:2] ==
                     ("unresolved", ".rodata") for i, j in changes):
                category = "anonymous_rodata_offsets"
            elif all(k == "anonymous_target" for k in kinds):
                category = "other_anonymous_offsets"
            else:
                category = "other_references"
        groups.setdefault(category, []).append(name)
    return dict(stock_sha256=report["stock_sha256"], candidate_sha256=report["candidate_sha256"],
                counts={k: len(v) for k, v in groups.items()}, names=groups,
                changed_instruction_fields=dict(fields), changed_reference_kinds=dict(refs),
                limitation="Instruction fields and reference kinds are diagnostic classifications. "
                           "They do not establish equivalent values, targets, or behavior.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "report", "differences", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    result = triage(a.stock, a.candidate, json.loads(a.report.read_text()),
                    json.loads(a.differences.read_text()))
    with a.output.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
