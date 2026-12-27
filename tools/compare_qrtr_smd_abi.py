#!/usr/bin/env python3
"""Compare five local provider-probe CRCs with the stock QRTR module."""
import argparse
import hashlib
import json
from pathlib import Path
from audit_offline_candidate import versions

NAMES = ("qrtr_endpoint_register", "qrtr_endpoint_unregister", "qrtr_endpoint_post",
         "qrtr_print_wakeup_reason", "qcom_glink_is_wakeup")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--symvers", type=Path, required=True)
    a = p.parse_args()
    stock = versions(a.stock)
    probe = {}
    for line in a.symvers.read_text().splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[1] in NAMES:
            if fields[1] in probe:
                raise ValueError("Duplicate probe export")
            probe[fields[1]] = fields[0]
    if set(probe) != set(NAMES) or not set(NAMES) <= stock.keys():
        raise ValueError("Missing probe or stock CRC")
    rows = {n: {"stock": stock[n], "probe": probe[n], "match": stock[n] == probe[n]}
            for n in NAMES}
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "probe_symvers_sha256": hashlib.sha256(a.symvers.read_bytes()).hexdigest(),
                      "symbols": rows, "matching": sum(r["match"] for r in rows.values()),
                      "scope": "Local public-header probe; provider ABI remains unverified."},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
