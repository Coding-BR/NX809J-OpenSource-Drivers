#!/usr/bin/env python3
"""Verify recorded live export ownership against a local original module.

Evidence records contain symbol names, owners and CRCs, never kernel addresses.
This checks the saved observation and the local module's CRC table.
"""
import argparse
import json
from pathlib import Path

from audit_offline_candidate import build_id, sha, versions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    args = parser.parse_args()
    evidence = json.loads(args.evidence.read_text())
    assert evidence["stock_identity"]["sha256"] == sha(args.stock.read_bytes())
    assert evidence["stock_identity"]["build_id"] == build_id(args.stock)
    assert evidence["stock_identity"]["state"] == "live"
    original, candidate = versions(args.stock), versions(args.candidate)
    assert original == candidate
    observed = evidence["stock_imports_and_live_exports"]
    assert set(observed) == set(original) - {"module_layout"}
    for symbol, record in observed.items():
        assert record["stock_crc"] == original[symbol], symbol
        assert record["owner"], symbol
    print(json.dumps({"status": "PASS", "verified_imports": len(observed),
                      "live_observation_utc": evidence["observed_utc"]}, indent=2))


if __name__ == "__main__":
    main()
