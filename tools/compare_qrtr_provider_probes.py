#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare full Qualcomm QRTR provider CRCs with the stock consumer."""
import argparse
import hashlib
import json
from pathlib import Path

from audit_offline_candidate import versions

NAMES = ("qrtr_endpoint_register", "qrtr_endpoint_unregister",
         "qrtr_endpoint_post", "qrtr_print_wakeup_reason")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "crisp", "lineage"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    stock = versions(args.stock)
    results = {}
    for name in ("crisp", "lineage"):
        path = getattr(args, name)
        exports = {}
        for line in path.read_text().splitlines():
            fields = line.split()
            if len(fields) >= 2 and fields[1] in NAMES:
                if fields[1] in exports:
                    raise ValueError("Duplicate export")
                exports[fields[1]] = fields[0]
        if set(exports) != set(NAMES) or not set(NAMES) <= stock.keys():
            raise ValueError("Missing export or stock import")
        rows = {n: dict(stock=stock[n], probe=exports[n], match=stock[n] == exports[n])
                for n in NAMES}
        results[name] = dict(matching=sum(row["match"] for row in rows.values()), symbols=rows)
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          providers=results, device_access=False,
                          scope="Full provider source builds with diagnostic kernel headers. Unresolved imports are expected. CRC differences remain."),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
