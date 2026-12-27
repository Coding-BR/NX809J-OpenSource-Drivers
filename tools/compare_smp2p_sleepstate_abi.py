#!/usr/bin/env python3
"""Compare the four SMEM provider-probe CRCs with the stock module."""
import argparse
import hashlib
import json
from pathlib import Path
from audit_offline_candidate import versions

NAMES = ("qcom_smem_alloc", "qcom_smem_get", "qcom_smem_state_get", "qcom_smem_state_update_bits")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--symvers", type=Path, required=True)
    p.add_argument("--provider-symvers", type=Path, help="CRC table generated from the full provider source")
    a = p.parse_args()
    stock = versions(a.stock)
    probe = {}
    for line in a.symvers.read_text().splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[1] in NAMES:
            if fields[1] in probe:
                raise ValueError("Duplicate probe symbol")
            probe[fields[1]] = fields[0]
    if set(probe) != set(NAMES) or not set(NAMES) <= stock.keys():
        raise ValueError("Missing stock or probe symbol")
    header_probe = probe.copy()
    if a.provider_symvers:
        provider = {}
        for line in a.provider_symvers.read_text().splitlines():
            fields = line.split()
            if len(fields) >= 2 and fields[1] in ("qcom_smem_state_get", "qcom_smem_state_update_bits"):
                if fields[1] in provider:
                    raise ValueError("Duplicate provider symbol")
                provider[fields[1]] = fields[0]
        if len(provider) != 2:
            raise ValueError("Missing provider symbols")
        probe.update(provider)
    rows = {n: {"stock": stock[n], "probe": probe[n], "match": stock[n] == probe[n]}
            for n in NAMES}
    result = {"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
              "probe_symvers_sha256": hashlib.sha256(a.symvers.read_bytes()).hexdigest(),
              "symbols": rows, "matching": sum(r["match"] for r in rows.values()),
              "scope": "Local CRC comparison; remote firmware shared-memory ABI remains unverified."}
    if a.provider_symvers:
        result["provider_symvers_sha256"] = hashlib.sha256(a.provider_symvers.read_bytes()).hexdigest()
        result["header_probe"] = header_probe
    print(json.dumps(result, indent=2, sort_keys=True))
    if not all(r["match"] for r in rows.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
