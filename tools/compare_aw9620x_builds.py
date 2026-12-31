#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare two AW9620x builds and the stock import versions without loading them."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from elftools.elf.elffile import ELFFile

STOCK_SHA = "3211fdc4b97aabe3c0db8f06f3ec07da8c3c382a6273412adb089940e9d4b532"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sections(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64":
            raise ValueError("Expected AArch64")
        return {s.name: hashlib.sha256(s.data()).hexdigest() for s in elf.iter_sections()
                if s["sh_flags"] & 2 and s["sh_type"] != "SHT_NOBITS"}


def versions(path):
    data = subprocess.check_output(["modprobe", "--show-modversions", str(path)], text=True)
    return dict(line.split()[::-1] for line in data.splitlines())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "repeat", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    if sha(a.stock) != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    x, y = sections(a.candidate), sections(a.repeat)
    v, w = versions(a.stock), versions(a.candidate)
    report = {"candidate_sha256": sha(a.candidate), "repeat_sha256": sha(a.repeat),
              "stock_sha256": STOCK_SHA, "allocated_sections_equal": x == y,
              "allocated_section_sha256": x, "stock_imports": len(v),
              "candidate_imports": len(w), "import_crcs_equal": v == w,
              "full_bytes_equal": sha(a.candidate) == sha(a.repeat),
              "builds": "Two module builds using the same prepared kernel output and source providers.",
              "scope": "No module was loaded. Allocated sections exclude NOBITS."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    if not all(report[key] for key in ("allocated_sections_equal", "import_crcs_equal", "full_bytes_equal")):
        raise SystemExit("Build comparison differs")


if __name__ == "__main__":
    main()
