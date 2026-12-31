#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Count exact build-source paths in QCACLD3 string sections."""
import argparse
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from compare_qcacld3_relocations import digest


def audit(candidate, source_root):
    root = str(source_root.resolve()).encode()
    with candidate.open("rb") as f:
        elf = ELFFile(f)
        counts = {sec.name: sec.data().count(root) for sec in elf.iter_sections()
                  if sec.name.startswith(".rodata.str")}
    return dict(candidate_sha256=digest(candidate), build_source_root_occurrences=counts,
                scope="Exact build source root occurrences in .rodata.str sections only. "
                      "Debug information and other sections were not checked.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate", "source-root", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    result = audit(a.candidate, a.source_root)
    with a.output.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
