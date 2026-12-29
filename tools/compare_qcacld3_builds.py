#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare two local QCACLD3 builds without asserting runtime equivalence."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from compare_qcacld3_baseline import inspect


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sections(path, source):
    raw, strings = defaultdict(list), {}
    with path.open("rb") as f:
        for section in ELFFile(f).iter_sections():
            if not section["sh_flags"] & 2:
                continue
            data = None if section["sh_type"] == "SHT_NOBITS" else section.data()
            raw[section.name].append((section["sh_size"], None if data is None else
                                      hashlib.sha256(data).hexdigest()))
            if section.name in (".rodata.str", ".rodata.str1.1") and data is not None:
                strings[section.name] = Counter(
                    s.replace(str(source).encode(), b"<SOURCE>")
                    for s in data.split(b"\0") if s)
    return raw, strings


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--first", type=Path, required=True)
    p.add_argument("--second", type=Path, required=True)
    p.add_argument("--first-source", type=Path, required=True)
    p.add_argument("--second-source", type=Path, required=True)
    a = p.parse_args()
    x, y = inspect(a.first), inspect(a.second)
    u, us = sections(a.first, a.first_source)
    v, vs = sections(a.second, a.second_source)
    changed = sorted(k for k in u.keys() | v.keys() if u[k] != v[k])
    report = {
        "scope": "Raw function bytes and allocated section bytes. String multisets normalized for source path only. Relocations and runtime behavior not compared.",
        "first_sha256": digest(a.first), "second_sha256": digest(a.second),
        "file_bytes_identical": digest(a.first) == digest(a.second),
        "first_function_entries": sum(map(len, x.values())),
        "second_function_entries": sum(map(len, y.values())),
        "matching_raw_function_entries": sum(sum((Counter(x[n]) & Counter(y[n])).values())
                                             for n in x.keys() & y.keys()),
        "allocated_section_names_first": len(u), "allocated_section_names_second": len(v),
        "different_allocated_sections": changed,
        "normalized_string_multisets_match": {
            k: us.get(k) == vs.get(k) for k in sorted(us.keys() | vs.keys())},
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
