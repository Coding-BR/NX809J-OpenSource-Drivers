#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Classify differing ARM64 instruction fields for selected QCACLD functions."""
import argparse
from collections import Counter
import json
from pathlib import Path
import struct

from classify_qcacld_differences import read


def field(a, b):
    # Only classify when every bit outside the immediate is identical.
    patterns = (
        ("unsigned_load_store_offset", 0x3b000000, 0x39000000, 0x003ffc00),
        ("unscaled_load_store_offset", 0x3b200000, 0x38000000, 0x001ff000),
        ("add_sub_immediate", 0x1f000000, 0x11000000, 0x003ffc00),
        ("mov_immediate", 0x7f800000, 0x52800000, 0x001fffe0),
        ("movk_immediate", 0x7f800000, 0x72800000, 0x001fffe0),
        ("conditional_branch_target", 0xff000010, 0x54000000, 0x00ffffe0),
        ("compare_branch_target", 0x7e000000, 0x34000000, 0x00ffffe0),
        ("test_branch_target", 0x7e000000, 0x36000000, 0x0007ffe0),
        ("branch_target", 0x7c000000, 0x14000000, 0x03ffffff),
    )
    for label, mask, opcode, immediate in patterns:
        if a & mask == opcode and (a & ~immediate) == (b & ~immediate):
            return label
    return "other"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--candidate", required=True, type=Path)
    p.add_argument("--review-list", required=True, type=Path)
    a = p.parse_args()
    selected = {n for n, v in json.loads(a.review_list.read_text())["functions"].items()
                if v["category"] == "other_instruction_changes"}
    sh, stock = read(a.stock)
    ch, candidate = read(a.candidate)
    results = {}
    for name in sorted(selected):
        x, y = stock.get(name, []), candidate.get(name, [])
        if len(x) != 1 or len(y) != 1 or len(x[0][0]) != len(y[0][0]) or x[0][1] or y[0][1]:
            results[name] = {"status": "unavailable"}
            continue
        words = []
        for i, ((u,), (v,)) in enumerate(zip(struct.iter_unpack("<I", x[0][0]),
                                              struct.iter_unpack("<I", y[0][0]))):
            if u != v:
                words.append({"offset": i * 4, "field": field(u, v),
                              "stock": f"{u:08x}", "candidate": f"{v:08x}"})
        results[name] = {"fields": dict(Counter(w["field"] for w in words)),
                         "changes": words}
    print(json.dumps({"scope": "Instruction-bit triage after relocation masking. A field label does not establish equivalent targets, layouts or behavior.",
                      "stock_sha256": sh, "candidate_sha256": ch, "functions": results}, indent=2))


if __name__ == "__main__":
    main()
