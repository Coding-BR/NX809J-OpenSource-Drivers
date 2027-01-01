#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the recorded signed BAM trial with a fresh unsigned build offline."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from sign_sensor_candidate import split_signature

TOOLS = Path(__file__).resolve().parent
PREVIOUS_SHA = "eece46d79f0a432064dd51418b582fd91320e70855f964f2ab5d33feb22d3a5a"
PAYLOAD_SHA = "cd7888462fa0f5cb82e39346dd2ec9690788931959d22a96866ad9749a7c47ef"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def compare(tool, previous, candidate, *args):
    output = subprocess.check_output([sys.executable, str(TOOLS / tool), "--stock", str(previous),
                                      "--candidate", str(candidate), *args], text=True)
    return json.loads(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous-signed", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    signed = args.previous_signed.read_bytes()
    payload, signature = split_signature(signed)
    if sha(signed) != PREVIOUS_SHA or sha(payload) != PAYLOAD_SHA or not signature:
        raise SystemExit("Previous module does not match the recorded signed trial")
    with tempfile.TemporaryDirectory() as directory:
        previous = Path(directory) / "previous.ko"
        previous.write_bytes(payload)
        runtime = compare("compare_module_runtime.py", previous, args.candidate, "--codetag-lines", "--named-bss")
        functions = compare("compare_ledtrig_functions.py", previous, args.candidate)
        versions = compare("compare_module_versions.py", previous, args.candidate)
        kcfi = compare("compare_module_kcfi.py", previous, args.candidate)
        metadata = compare("compare_module_metadata.py", previous, args.candidate)["metadata"]
    raw_matches = sum(bool(v["stock"] and v["candidate"] and
                           v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"] and
                           v["direct_external_branches_match"] and v["indirect_call_count_matches"])
                      for v in functions.values())
    crc_matches = all(not versions[k]["stock_only"] and not versions[k]["candidate_only"] and
                      not versions[k]["crc_differences"] for k in ("imports", "exports"))
    result = dict(previous_signed_sha256=sha(signed), previous_payload_sha256=sha(payload),
                  candidate_sha256=sha(args.candidate.read_bytes()), raw_functions_matching=raw_matches,
                  raw_functions_compared=len(functions), runtime_match=runtime["match"],
                  content_sections_matching=runtime["content_sections"], versions_match=crc_matches,
                  kcfi_prefixes_matching=kcfi["shared_tag_count"] if not kcfi["differences"] else 0,
                  kcfi_stock_only=kcfi["stock_only"], kcfi_candidate_only=kcfi["candidate_only"],
                  metadata={k: v for k, v in metadata.items()}, device_access=False,
                  limitations=["Runtime section bytes and relocations are compared within the comparator scope.",
                               "Different vermagic and build identity prevent treating the unsigned build as the installed file.",
                               "No new device or hardware test is performed."])
    print(json.dumps(result, indent=2))
    assert raw_matches == len(functions) == 33 and runtime["match"] and crc_matches
    assert all(runtime["content_sections"].values())
    assert kcfi["shared_tag_count"] == 27 and not kcfi["differences"]
    assert not kcfi["stock_only"] and not kcfi["candidate_only"]


if __name__ == "__main__":
    main()
