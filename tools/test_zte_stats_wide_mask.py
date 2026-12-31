#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ARM64 parser behavior and guard the caller word for large CPU counts."""
import argparse
import hashlib
import json
from pathlib import Path
from verify_stats_binary import emulate, parse_list, read_elf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    stock = read_elf(args.stock)["zte_parse"]
    candidate = read_elf(args.candidate)["zte_parse"]
    texts = ("", "0", "0-7", "31", "32", "33", "62", "63", "64", "65",
             "127", "128", "511", "0,31,32,63", "bad", "7-2")
    count = 0
    for cpus in (1, 8, 31, 32, 33, 63, 64):
        for text in texts:
            data = (len(text) + 5, text.encode() + b"\0")
            for fail in (False, True):
                left = emulate(stock, data, cpus, fail_alloc=fail, guard=True)
                right = emulate(candidate, data, cpus, fail_alloc=fail, guard=True)
                if left != right:
                    raise AssertionError((cpus, text, fail, left, right))
                count += 1
    wide = 0
    for cpus in (65, 66, 128, 129, 512):
        for text in texts:
            data = (len(text) + 5, text.encode() + b"\0")
            result, word, calls = emulate(candidate, data, cpus, guard=True)
            expected_result, bits = parse_list(text, cpus)
            assert result == expected_result and int.from_bytes(bytes.fromhex(word), "little") == (
                bits & ((1 << 64) - 1)), (cpus, text, result, word)
            assert calls.count("__kmalloc_noprof") == 2 and calls.count("kfree") == 2, calls
            failed = emulate(candidate, data, cpus, fail_bitmap=True, guard=True)
            assert failed[0] == -12 and failed[2].count("kfree") == 1, failed
            wide += 2
    report = {
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "stock_comparisons_passed": count,
        "stock_cpu_counts": [1, 8, 31, 32, 33, 63, 64],
        "wide_candidate_cases_passed": wide,
        "wide_cpu_counts": [65, 66, 128, 129, 512],
        "scope": "ARM64 emulation with modeled allocation and bitmap parsing. Guard checks the caller's single word. Stock is not executed above 64 CPUs because its caller supplies one word.",
    }
    text = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
