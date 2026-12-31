#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Separate SYNX diagnostic line changes from other ARM64 function differences."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


MOV_W3_MASK = 0xffe0001f
MOV_W3 = 0x52800003
FORMAT = b"synx: %4s: %s: %d:"


def line_positions(tokens):
    def printk(i):
        t = tokens[i]
        return t[0] == "relocation" and t[3] == ("external", "_printk", 0)

    def format_near(i):
        return any(t[0] == "relocation" and t[3][0] == "string"
                   and FORMAT in bytes.fromhex(t[3][1])
                   for t in tokens[max(0, i - 12):i])

    positions = set()
    for i, token in enumerate(tokens):
        if token[0] != "word" or token[1] & MOV_W3_MASK != MOV_W3:
            continue
        # Direct argument setup, or an immediate unconditional jump to a
        # shared printk call. Do not follow arbitrary control flow.
        def call_after_moves(start):
            for j in range(start, min(len(tokens), start + 4)):
                if printk(j):
                    return True
                t = tokens[j]
                # Only accept register moves to registers other than w3/x3.
                if (t[0] != "word" or t[1] & 0x7fe0ffe0 != 0x2a0003e0
                        or t[1] & 31 == 3):
                    return False
            return False

        direct = call_after_moves(i + 1)
        shared = False
        if i + 1 < len(tokens):
            branch = tokens[i + 1]
            if branch[0] == "branch" and branch[1:3] == (0x14000000, "within"):
                target = branch[3] // 4
                shared = 0 <= target < len(tokens) and call_after_moves(target)
        if (direct or shared) and format_near(i):
            positions.add(i)
    return positions


def classify(a, b):
    if a["size"] != b["size"] or a["unknown_relocations"] or b["unknown_relocations"]:
        return "review", []
    x, y = a["tokens"], b["tokens"]
    positions = line_positions(x) & line_positions(y)
    changes = []
    for i, (u, v) in enumerate(zip(x, y)):
        if u == v:
            continue
        if (i in positions and u[0] == v[0] == "word"
                and u[1] & MOV_W3_MASK == v[1] & MOV_W3_MASK == MOV_W3):
            changes.append({"offset": hex(i * 4), "stock": (u[1] >> 5) & 0xffff,
                            "candidate": (v[1] >> 5) & 0xffff})
        else:
            return "review", []
    return ("printk_lines_only" if changes else "normalized_match"), changes


def main():
    from audit_arm64_function_differences import inspect
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--candidate", required=True, type=Path)
    args = p.parse_args()
    stock, candidate = inspect(args.stock, merge_constants=True), inspect(args.candidate, merge_constants=True)
    names = set(stock) & set(candidate)
    unique = {n for n in names if len(stock[n]) == len(candidate[n]) == 1}
    stock, candidate = inspect(args.stock, unique, True), inspect(args.candidate, unique, True)
    counts, changed, review = Counter(), {}, []
    for name in sorted(unique):
        status, lines = classify(stock[name][0], candidate[name][0])
        counts[status] += 1
        if status == "printk_lines_only":
            changed[name] = lines
        elif status == "review":
            review.append(name)
    print(json.dumps({
        "scope": "Unique shared functions with identifiable relocations and fixed-size read-only constants. Only w3 immediates near "
                 "SYNX-format _printk calls are ignored. This is not whole-module equivalence.",
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "shared_unique_functions": len(unique), "duplicate_names": sorted(names - unique),
        "counts": dict(counts), "printk_lines_only": changed, "review": review,
    }, indent=2))


if __name__ == "__main__":
    main()
