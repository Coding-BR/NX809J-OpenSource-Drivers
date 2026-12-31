#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ARM64 NVMEM save paths at Linux error-pointer boundaries."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random

from compare_arm64_function_branches import inspect
from test_zte_reboot_ext_emulation import MASK, Module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    old, new = Module(args.stock, 160), Module(args.candidate, 168)
    values = (0, 1, 0x1234, *(n & MASK for n in (-4097, -4096, -4095, -4094, -1)))
    cases = 0
    for cells in itertools.product(values, repeat=4):
        left, right = old.save_case(cells), new.save_case(cells)
        if left != right:
            raise AssertionError(("boundary", cells, left, right))
        cases += 1
    rng = random.Random(809)
    random_cases = 0
    for _ in range(512):
        cells = tuple(rng.choice(values) for _ in range(4))
        saved = bytes(rng.randrange(256) for _ in range(12))
        null = bool(rng.randrange(8) == 0)
        left, right = old.save_case(cells, null, saved), new.save_case(cells, null, saved)
        if left != right:
            raise AssertionError(("payload", cells, saved.hex(), null, left, right))
        random_cases += 1
    stock, candidate = inspect(args.stock), inspect(args.candidate)
    raw, normalized = [], []
    for name, original in sorted(stock.items()):
        other = candidate.get(name)
        if other and original["raw_sha256"] == other["raw_sha256"]:
            raw.append(name)
        if other and original["branch_normalized_sha256"] == other["branch_normalized_sha256"]:
            normalized.append(name)
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({
        "scope": "ARM64 emulation of NVMEM save and direct branch normalization; no hardware execution",
        "stock_sha256": sha(args.stock), "candidate_sha256": sha(args.candidate),
        "error_pointer_boundaries": [-4097, -4096, -4095, -4094, -1],
        "boundary_combinations": cases, "seed": 809, "random_payload_cases": random_cases,
        "differences": 0, "stock_functions": len(stock), "candidate_functions": len(candidate),
        "raw_matches": len(raw), "branch_normalized_matches": len(normalized),
        "branch_only_matches": sorted(set(normalized) - set(raw)),
        "unresolved_functions": sorted(set(stock) - set(normalized)),
        "limitations": ["NVMEM writes and kernel logging are simulated",
                        "Branch normalization does not compare referenced data or prove runtime equivalence"]
    }, indent=2))


if __name__ == "__main__":
    main()
