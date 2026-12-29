#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize separate offline mac80211 function-audit experiments."""
import argparse
import json
from pathlib import Path

VARIANTS = ("baseline", "cfg", "cfg_padding", "main", "main_padding", "main_util_padding")
FUNCTIONS = ("ieee80211_del_intf_link", "ieee80211_get_tx_power",
             "ieee80211_set_tx_power", "ieee80211_start_ap", "ieee80211_register_hw",
             "ieee80211_reconfig", "ieee80211_check_rate_mask")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for variant in VARIANTS:
        parser.add_argument("--" + variant.replace("_", "-"), type=Path, required=True)
    args = parser.parse_args()
    reports = {v: json.loads(getattr(args, v).read_text()) for v in VARIANTS}
    if len({r["stock_sha256"] for r in reports.values()}) != 1:
        raise ValueError("All reports must use the same stock module")
    indexes = {v: {r["name"]: r for r in report["functions"]} for v, report in reports.items()}
    rows = []
    for name in FUNCTIONS:
        rows.append({"name": name, "stock_sizes": indexes["baseline"][name]["stock_sizes"],
                     "variants": {v: {"sizes": indexes[v][name]["candidate_sizes"],
                                       "status": indexes[v][name]["status"]} for v in VARIANTS}})
    print(json.dumps({"scope": "Selected static comparisons. The diagnostic variants revert upstream "
                     "fixes and/or modify private layouts. They must never be installed.",
                      "stock_sha256": reports["baseline"]["stock_sha256"],
                      "variants": {v: {"sha256": r["candidate_sha256"], "counts": r["counts"]}
                                   for v, r in reports.items()}, "functions": rows}, indent=2))


if __name__ == "__main__":
    main()
