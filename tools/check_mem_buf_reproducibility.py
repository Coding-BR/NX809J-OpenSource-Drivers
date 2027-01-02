#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check two independent mem_buf build receipts and their actual ELF files."""
import argparse
import hashlib
import json
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compare(first, second):
    receipts = [json.loads((p / "report.json").read_text()) for p in (first, second)]
    hashes = [digest(p / "candidate/mem_buf.ko") for p in (first, second)]
    for receipt, actual in zip(receipts, hashes):
        if (receipt["candidate_sha256"] != actual or receipt["state"] != "offline_source_match"
                or not receipt["normalized_runtime_match"] or not receipt["import_versions_match"]
                or not receipt["export_versions_match"] or receipt["device_test"]):
            raise ValueError("Invalid or incomplete offline build receipt")
    if (hashes[0] != hashes[1] or receipts[0]["stock_sha256"] != receipts[1]["stock_sha256"]
            or receipts[0]["provider_receipts"] != receipts[1]["provider_receipts"]):
        raise ValueError("Independent builds or provider receipts differ")
    return {"stock_sha256": receipts[0]["stock_sha256"], "build_sha256": hashes,
            "byte_identical": True, "provider_receipts_match": True, "device_test": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    args = parser.parse_args()
    if args.first.resolve() == args.second.resolve():
        parser.error("Use two distinct build directories")
    print(json.dumps(compare(args.first, args.second), indent=2))


if __name__ == "__main__":
    main()
