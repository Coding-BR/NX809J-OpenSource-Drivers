#!/usr/bin/env python3
"""Compare local kernel module symbol versions and exports with kmod."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def versions(path, option):
    output = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc.lower() for crc, name in
            (line.split() for line in output.splitlines() if line.strip())}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compare(left, right):
    shared = left.keys() & right.keys()
    return {"stock_count": len(left), "candidate_count": len(right),
            "matching": sorted(k for k in shared if left[k] == right[k]),
            "stock_only": sorted(left.keys() - right.keys()),
            "candidate_only": sorted(right.keys() - left.keys()),
            "crc_differences": {k: {"stock": left[k], "candidate": right[k]}
                                for k in sorted(shared) if left[k] != right[k]}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    result = {"stock_sha256": digest(args.stock),
              "candidate_sha256": digest(args.candidate)}
    for label, option in (("imports", "--show-modversions"),
                          ("exports", "--show-exports")):
        result[label] = compare(versions(args.stock, option),
                                versions(args.candidate, option))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
