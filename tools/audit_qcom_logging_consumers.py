#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Cross-check logging import CRCs across original local NX809J modules."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from collect_qcom_logging_ownership import SYMBOLS


def versions(path):
    result = subprocess.run(["modprobe", "--show-modversions", str(path)], text=True, capture_output=True)
    if result.returncode and "No data available" not in result.stderr:
        raise ValueError(f"{path.name}: {result.stderr.strip()}")
    return {name: crc for crc, name in (line.split() for line in result.stdout.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--modules", type=Path, required=True)
    p.add_argument("--reference", type=Path, required=True)
    args = p.parse_args()
    ref = versions(args.reference)
    expected = {symbol: ref[symbol] for symbol in SYMBOLS}
    files = sorted(args.modules.glob("*.ko"))
    consumers, conflicts = [], []
    for path in files:
        entries = {name: crc for name, crc in versions(path).items() if name in expected}
        if not entries:
            continue
        record = {"module": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                  "imports": entries}
        consumers.append(record)
        if any(crc != expected[name] for name, crc in entries.items()):
            conflicts.append(record)
    if not consumers:
        raise SystemExit("No logging consumers found")
    print(json.dumps({"reference": args.reference.name, "expected": expected,
                      "modules_scanned": len(files), "consumer_count": len(consumers),
                      "consumers": consumers, "conflicts": conflicts,
                      "provider_binary_verified": False}, indent=2))
    if conflicts:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
