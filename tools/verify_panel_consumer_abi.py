#!/usr/bin/env python3
"""Compare a panel consumer's imports with the actual provider's exports offline."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

NAMES = ("panel_event_notifier_register", "panel_event_notifier_unregister")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def symbols(path, option):
    output = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in output.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("provider-stock", "provider-build", "consumer-stock", "consumer-build",
                 "provider-header", "consumer-header"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    pe = symbols(a.provider_stock, "--show-exports")
    pb = symbols(a.provider_build, "--show-exports")
    cs = symbols(a.consumer_stock, "--show-modversions")
    cb = symbols(a.consumer_build, "--show-modversions")
    rows = {n: {"provider_stock": pe.get(n), "provider_build": pb.get(n),
                "consumer_stock": cs.get(n), "consumer_build": cb.get(n)} for n in NAMES}
    match = all(len(set(v.values())) == 1 and None not in v.values() for v in rows.values())
    header_match = sha(a.provider_header) == sha(a.consumer_header)
    result = {"status": "PASS" if match and header_match else "NOT_VERIFIED",
              "device_access": False, "header_sha256": sha(a.consumer_header),
              "headers_identical": header_match, "symbols": rows,
              "provider_stock_sha256": sha(a.provider_stock),
              "provider_build_sha256": sha(a.provider_build),
              "consumer_stock_sha256": sha(a.consumer_stock),
              "consumer_build_sha256": sha(a.consumer_build)}
    print(json.dumps(result, indent=2, sort_keys=True))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
