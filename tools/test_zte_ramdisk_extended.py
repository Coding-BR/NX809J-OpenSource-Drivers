#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare additional ramdisk reboot paths using the offline ARM64 service model."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_ramdisk_reboot_emulation import Ramdisk, CELL, ERR, MASK


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = Ramdisk(a.stock), Ramdisk(a.candidate)
    counts, failures = {}, []

    def check(group, case, method):
        counts[group] = counts.get(group, 0) + 1
        left = getattr(stock, method)(*case)
        right = getattr(candidate, method)(*case)
        if left != right:
            failures.append({"group": group, "case": repr(case)})

    for value, cell, rc in itertools.product(range(256), (0, CELL, ERR), (-5, 0, 1)):
        check("write_all_bytes", (1, True, True, cell, value, rc), "write_case")
    for length, pointer, active, cell in itertools.product(
            (0, 2, 3, 0x7fffffff, 0x80000000, 0xffffffff), (False, True),
            (False, True), (0, CELL, MASK - 4095, MASK)):
        check("write_invalid_lengths", (length, pointer, active, cell, 0x42, 0), "write_case")
    flags = (("alloc_fail", True), ("kobj_error", -12), ("group_error", -5),
             ("get_error", True), ("read_error", True), ("parse_error", True),
             ("lookup_error", True), ("map_error", True))
    lines = (b"", b"abc\r\n", b"Serial Number = ABC\r\n",
             b"OCP Occured: railStatus: fault\r\n",
             b"Serial Number = ABC\r\nOCP Occured: railStatus: fault\r\n",
             b"x" * 129 + b"Serial Number = ABC\n")
    for mask in range(1 << len(flags)):
        options = dict(flag for i, flag in enumerate(flags) if mask & (1 << i))
        for line, initial in itertools.product(lines, (b"", b"previous")):
            check("probe_combined_errors", (line, options, initial), "probe_case")
    result = {
        "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
        "cases": counts, "mismatches": len(failures), "first_mismatches": failures[:20],
        "scope": "ARM64 emulation with modeled kernel services. Physical hardware and concurrency are untested.",
    }
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print("Cases:", sum(counts.values()), "mismatches:", len(failures))
    raise SystemExit(bool(failures))


if __name__ == "__main__":
    main()
