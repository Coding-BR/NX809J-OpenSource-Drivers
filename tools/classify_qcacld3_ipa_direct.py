#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Classify unresolved IPA function comparisons without assuming data equivalence."""
import argparse
import ast
import json
from pathlib import Path

from compare_qcacld3_relocations import digest, read_elf


def classify(stock, candidate, report, differences):
    if (digest(stock), digest(candidate)) != (report["stock_sha256"], report["candidate_sha256"]):
        raise ValueError("Comparison hashes do not match the supplied modules")
    if len(set(differences)) != report["nonmatching_or_unresolved_names"]:
        raise ValueError("Unexpected difference list")
    old, new = read_elf(stock, differences), read_elf(candidate, differences)
    groups = {name: [] for name in ("anonymous_rodata_offsets", "same_references_unresolved",
                                     "other", "ambiguous_or_missing")}
    for name in differences:
        a, b = old["explanations"].get(name, []), new["explanations"].get(name, [])
        if len(a) != 1 or len(b) != 1:
            groups["ambiguous_or_missing"].append(name)
            continue
        x, y = a[0], b[0]
        rx, ry = x[1], y[1]
        if x[0] != y[0] or len(rx) != len(ry):
            groups["other"].append(name)
            continue
        if rx == ry and any(ast.literal_eval(r[2])[0] == "unresolved" for r in rx):
            groups["same_references_unresolved"].append(name)
            continue
        changed = [(i, j) for i, j in zip(rx, ry) if i != j]
        def anonymous_pair(i, j):
            a, b = ast.literal_eval(i[2]), ast.literal_eval(j[2])
            return (i[:2] == j[:2] and len(a) == len(b) == 3 and
                    a[:2] == b[:2] == ("unresolved", ".rodata"))
        if changed and all(anonymous_pair(i, j) for i, j in changed):
            groups["anonymous_rodata_offsets"].append(name)
        else:
            groups["other"].append(name)
    return dict(stock_sha256=report["stock_sha256"], candidate_sha256=report["candidate_sha256"],
                counts={k: len(v) for k, v in groups.items()}, names=groups,
                limitation="Anonymous offsets are not proof of equal data. "
                           "The referenced data and its relocations still require comparison.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "report", "differences", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    result = classify(a.stock, a.candidate, json.loads(a.report.read_text()),
                      json.loads(a.differences.read_text()))
    with a.output.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
