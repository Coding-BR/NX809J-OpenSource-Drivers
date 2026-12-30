#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ZRAM backing-device page boundaries using the offline ARM64 model."""
import argparse
import hashlib
import json
from pathlib import Path

from test_zram_backing_emulation import Backing, LAYOUT

SIZES = (0, 1, 4095, 4096, 4097, 8191, 8192, 65536, 1048576)


def cases():
    for size in SIZES:
        for old in (False, True):
            yield f"size_{size}_old_{int(old)}", {"size": size, "old": old}
        if size >= 4096:
            for error in ("name_oom", "open_error", "regular", "bitmap_oom", "initialized"):
                yield f"size_{size}_{error}", {"size": size, "old": True, error: True}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    layout = json.loads(LAYOUT.read_text())["values"]
    stock, candidate = (Backing(path, layout) for path in (args.stock, args.candidate))
    results = {}
    for name, case in cases():
        old, new = stock.run_case(case), candidate.run_case(case)
        equal = old == new
        # Linux 6.12 rejects devices with fewer than one page. The stock
        # model accepts them when its zero-size allocation returns a pointer.
        expected_state = ({"backing_dev": "old", "bdev": "old", "bitmap": "old",
                           "nr_pages": 17} if case.get("old") else
                          {"backing_dev": None, "bdev": None, "bitmap": None, "nr_pages": 0})
        guarded = (case["size"] < 4096 and old["return"] >= 0
                   and new["return"] == -22 and new["state"] == expected_state
                   and ("close", "new") in new["events"]
                   and not any(isinstance(e, (list, tuple)) and e[0] == "allocate_bitmap"
                               for e in new["events"]))
        classification = "match" if equal else "zero_page_guard" if guarded else "unexpected"
        results[name] = {"input": case, "classification": classification,
                         "stock": old, "candidate": new}
    counts = {kind: sum(r["classification"] == kind for r in results.values())
              for kind in ("match", "zero_page_guard", "unexpected")}
    report = {"scope": "ARM64 backing_dev_store with mocked services and 4 KiB pages; no device access",
              "stock_sha256": sha(args.stock), "candidate_sha256": sha(args.candidate),
              "layout_sha256": sha(LAYOUT), "counts": counts, "cases": results,
              "device_test": False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(counts, sort_keys=True))
    if counts["unexpected"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
