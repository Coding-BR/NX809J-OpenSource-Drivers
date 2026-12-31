#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the previous and corrected WALT history paths with stock."""
import argparse
import json
from pathlib import Path

from test_sched_walt_nbia_emulation import Image, STOCK_SHA256, digest, history_cases

PREVIOUS_SHA256 = "4b11f3a799b2fb40a3cd5501d81729f08c6e6ea9a414d1ac1a53add9c5fb0270"


def compare(stock, candidate):
    counts = {"cases": 0, "mismatches": 0}

    def check(name, results, case):
        counts["cases"] += 1
        counts["mismatches"] += int(results[0] != results[1])

    history_cases([Image(stock), Image(candidate)], check)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "previous", "candidate"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if digest(args.stock) != STOCK_SHA256 or digest(args.previous) != PREVIOUS_SHA256:
        raise SystemExit("Unexpected reference hash")
    previous = compare(args.stock, args.previous)
    candidate = compare(args.stock, args.candidate)
    report = {"stock_sha256": digest(args.stock), "previous_sha256": digest(args.previous),
              "candidate_sha256": digest(args.candidate), "previous": previous, "candidate": candidate,
              "passed": previous["mismatches"] > 0 and candidate["mismatches"] == 0,
              "scope": "Emulated history state and calls with a stubbed NBIA boost. No device test."}
    output = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.report:
        args.report.write_text(output)
    print(output, end="")
    raise SystemExit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
