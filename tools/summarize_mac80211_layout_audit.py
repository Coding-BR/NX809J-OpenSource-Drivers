#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize baseline and isolated layout diagnostic function audits."""
import argparse
from collections import Counter
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "padding", "unsafe-chanctx"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    reports = [json.loads(p.read_text()) for p in
               (args.baseline, args.padding, args.unsafe_chanctx)]
    if len({r["stock_sha256"] for r in reports}) != 1:
        raise SystemExit("Stock module hashes differ")
    tables = [{r["name"]: r for r in report["functions"]} for report in reports]
    if any(t.keys() != tables[0].keys() for t in tables[1:]):
        raise SystemExit("Function name sets differ")
    changes = []
    for before, after in zip(tables, tables[1:]):
        counts = Counter((before[n]["status"], after[n]["status"]) for n in before
                         if before[n]["status"] != after[n]["status"])
        changes.append([{"from": a, "to": b, "count": count}
                        for (a, b), count in sorted(counts.items())])
    rows = []
    for name in sorted(tables[0]):
        statuses = [table[name]["status"] for table in tables]
        if all(status == "normalized_match" for status in statuses):
            continue
        rows.append({"name": name, "status": statuses,
                     "stock_sizes": tables[0][name]["stock_sizes"],
                     "candidate_sizes": [t[name]["candidate_sizes"] for t in tables],
                     "source_leads": tables[0][name]["source_leads"]})
    result = {
        "scope": "Unique function names, supported relocations and identifiable targets. "
                 "The padding and unsafe channel-context variants are diagnostics only. "
                 "Matches do not establish data or runtime equivalence.",
        "variant_order": ["baseline", "padding_diagnostic", "unsafe_chanctx_diagnostic"],
        "stock_sha256": reports[0]["stock_sha256"],
        "candidate_sha256": [r["candidate_sha256"] for r in reports],
        "counts": [r["counts"] for r in reports],
        "transitions": changes,
        "review": rows,
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
