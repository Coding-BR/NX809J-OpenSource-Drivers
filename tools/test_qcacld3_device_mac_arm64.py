#!/usr/bin/env python3
"""Compare local ARM64 routines using read-only firmware files from an ADB device."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import re
import subprocess

from test_qcacld3_mac_arm64 import Emulator


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    base = "/vendor/firmware/wlan/qca_cld/peach_v2/"
    data = {}
    for name in ("wifimac.dat", "wlan_mac.bin"):
        proc = subprocess.run(
            [args.adb, "exec-out", "su", "-c", "cat " + base + name],
            capture_output=True, timeout=20, check=False)
        if proc.returncode or not 0 < len(proc.stdout) <= 2047:
            raise SystemExit("Cannot read a supported firmware file: " + name)
        data[name] = proc.stdout
    if not re.fullmatch(rb"\s*wifiaddr:\s*(?:0x[0-9a-fA-F]{2}\s*){6}", data["wifimac.dat"]):
        raise SystemExit("Unsupported ZTE input format for the bounded stock sscanf model")
    units = [Emulator(path) for path in (args.stock, args.candidate)]
    results = {}
    for name, case in (
        ("zte", {"input": data["wifimac.dat"]}),
        ("standard", {"input": None, "standard_input": data["wlan_mac.bin"]}),
    ):
        observations = [unit.run({**case, "capture_addresses": True}) for unit in units]
        stock, candidate = observations
        results[name] = {
            "status": [stock["status"], candidate["status"]],
            "count": [stock["count"], candidate["count"]],
            "addresses_match": stock["address_bytes"] == candidate["address_bytes"],
            "events_match": stock["events"] == candidate["events"],
        }
        if stock["status"] != candidate["status"] or stock["count"] != candidate["count"] or not all(
                results[name][key] for key in ("addresses_match", "events_match")):
            raise SystemExit("Comparison failed for " + name)

    def digest(path):
        with path.open("rb") as f:
            return file_digest(f, "sha256").hexdigest()

    print(json.dumps({
        "scope": "Local ARM64 emulation with read-only files from the device",
        "stock_sha256": digest(args.stock),
        "candidate_sha256": digest(args.candidate),
        "privacy": "Firmware contents, MAC addresses and their hashes are omitted.",
        "limitations": "Firmware lookup, memory, hex conversion, population and SME are mocked. No candidate is loaded on the device.",
        "cases": results,
    }, indent=2))


if __name__ == "__main__":
    main()
