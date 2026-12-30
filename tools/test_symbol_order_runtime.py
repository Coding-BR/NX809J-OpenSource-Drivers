#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the symbol-order comparator against controlled changes to a candidate."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import tempfile
from elftools.elf.elffile import ELFFile
from compare_symbol_order_runtime import compare


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True)
    parser.add_argument("--candidate", required=True)
    args = parser.parse_args()
    baseline = compare(args.stock, args.candidate)["match"]
    if not baseline:
        raise SystemExit("Baseline does not match")
    raw = Path(args.candidate).read_bytes()
    with Path(args.candidate).open("rb") as stream:
        elf = ELFFile(stream)
        offsets = {name: elf.get_section_by_name(name)["sh_offset"]
                   for name in (".text", ".data", ".rodata.str1.1", ".init.eh_frame", ".rela.text")}
    tests = {}
    with tempfile.TemporaryDirectory(prefix="nx809j-negative-") as directory:
        changed = Path(directory) / "changed.ko"
        for name, offset in offsets.items():
            data = bytearray(raw)
            offset += 8 if name in (".init.eh_frame", ".rela.text") else 0
            data[offset] ^= 1
            changed.write_bytes(data)
            try:
                rejected = not compare(args.stock, changed)["match"]
                reason = "comparison_mismatch"
            except (ValueError, struct.error) as exc:
                rejected, reason = True, type(exc).__name__
            tests[name] = {"rejected": rejected, "reason": reason}
    print(json.dumps({"baseline_match": baseline, "candidate_sha256": hashlib.sha256(raw).hexdigest(),
                      "mutated_sections": tests}, indent=2))
    if not all(item["rejected"] for item in tests.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
