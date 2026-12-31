#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Review QCACLD3 branch-target changes with symbolic disassembly."""
import argparse
import json
from pathlib import Path
import struct

from classify_qcacld_differences import read
from compare_qcacld3_control_flow import canonicalize, inspect
from compare_qcacld3_relocations import digest, read_elf
from triage_qcacld3_instruction_fields import field


def prove(stock, candidate, triage, objdump):
    hashes = digest(stock), digest(candidate)
    if hashes != (triage["stock_sha256"], triage["candidate_sha256"]):
        raise ValueError("Triage hashes do not match the supplied modules")
    _, old = read(stock)
    _, new = read(candidate)
    selected = []
    for name in triage["names"]["normalized_bytes_differ"]:
        x, y = old.get(name, []), new.get(name, [])
        if len(x) != 1 or len(y) != 1 or len(x[0][0]) != len(y[0][0]) or len(x[0][0]) % 4:
            continue
        if any(field(a[0], b[0]) == "branch_target" for a, b in
               zip(struct.iter_unpack("<I", x[0][0]), struct.iter_unpack("<I", y[0][0])) if a != b):
            selected.append(name)
    left = read_elf(stock, selected)["explanations"]
    right = read_elf(candidate, selected)["explanations"]
    results = {}
    for name in selected:
        try:
            a = canonicalize(inspect(stock, name, objdump, left), name, None, True)
            b = canonicalize(inspect(candidate, name, objdump, right), name, None, False)
            results[name] = dict(symbolic_instructions_match=a == b,
                                 instruction_counts=[len(a), len(b)])
        except ValueError as exc:
            results[name] = dict(symbolic_instructions_match=False, error=str(exc))
    return dict(stock_sha256=hashes[0], candidate_sha256=hashes[1], functions=results,
                matching=sum(r["symbolic_instructions_match"] for r in results.values()),
                limitation="Symbolic disassembly compares direct operands and references. "
                           "It does not establish transitive data or runtime equivalence.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "triage", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--objdump", default="llvm-objdump")
    a = p.parse_args()
    result = prove(a.stock, a.candidate, json.loads(a.triage.read_text()), a.objdump)
    with a.output.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
