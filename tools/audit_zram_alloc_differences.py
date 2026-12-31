#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Account for the ZRAM candidate's allocated-section differences."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()

    def sections(path):
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            return {name: elf.get_section_by_name(name).data()
                    for name in ("__bug_table", ".modinfo")}

    old, new = sections(args.stock), sections(args.candidate)
    a, b = old["__bug_table"], new["__bug_table"]
    if len(a) != len(b) or len(a) % 12:
        raise ValueError("Expected 12-byte relative verbose bug entries")
    lines = []
    for offset in range(0, len(a), 12):
        x, y = (struct.unpack_from("<iiHH", data, offset) for data in (a, b))
        if x[:2] != y[:2] or x[3] != y[3]:
            raise ValueError("Bug address placeholders or flags changed")
        if x[2] != y[2]:
            lines.append({"entry": offset // 12, "stock_line": x[2],
                          "candidate_line": y[2], "flags": x[3]})
    x, y = (Counter(data[".modinfo"].split(b"\0")) for data in (old, new))
    stock_only = [v.decode() for v in (x - y).elements()]
    candidate_only = [v.decode() for v in (y - x).elements()]
    # Full relocation comparison is required separately. The two pointer fields
    # in each bug entry are placeholders in the relocatable ELF.
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": sha(args.stock), "candidate_sha256": sha(args.candidate),
                      "bug_entries": len(a) // 12, "bug_line_differences": lines,
                      "modinfo_stock_only": stock_only, "modinfo_candidate_only": candidate_only,
                      "scope": "Bug entry line numbers and module metadata only; compare relocations separately."},
                     indent=2))


if __name__ == "__main__":
    main()
