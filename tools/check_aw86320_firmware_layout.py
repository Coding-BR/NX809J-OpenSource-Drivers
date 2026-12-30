#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the local AW86320 candidate's firmware layout without loading it."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys


def inspect(data):
    if len(data) < 21:
        return {"status": "INVALID_HEADER", "size": len(data)}
    count = data[12]
    offset = 21 + count
    length = struct.unpack_from("<H", data, 10)[0]
    checksum = struct.unpack_from("<I", data)[0]
    checks = {
        "header_bounds": count <= 9 and offset <= len(data),
        "payload_bounds": offset <= len(data) and length <= 700 and length <= len(data) - offset,
        "checksum": offset <= len(data) and sum(data[offset:]) == checksum,
    }
    return {"status": "PASS_LAYOUT" if all(checks.values()) else "INVALID_LAYOUT",
            "sha256": hashlib.sha256(data).hexdigest(), "size": len(data),
            "count": count, "offset": offset, "payload_length": length, "checks": checks}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Local file or - for standard input")
    args = parser.parse_args()
    data = sys.stdin.buffer.read() if args.input == "-" else Path(args.input).read_bytes()
    result = inspect(data)
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS_LAYOUT":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
