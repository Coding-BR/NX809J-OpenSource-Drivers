#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify full-file reproducibility and compare named ELF string sections to stock."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from elftools.elf.elffile import ELFFile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def strings(path):
    with path.open("rb") as f:
        return {s.name: sha(s.data()) for s in ELFFile(f).iter_sections()
                if s.name in (".rodata.str", ".rodata.str1.1")}


def vermagic(path):
    return subprocess.check_output(["modinfo", "-F", "vermagic", str(path)], text=True).strip()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "first", "second", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    first, second = a.first.read_bytes(), a.second.read_bytes()
    stock_strings, candidate_strings = strings(a.stock), strings(a.first)
    report = {
        "stock_sha256": sha(a.stock.read_bytes()),
        "first_sha256": sha(first), "second_sha256": sha(second),
        "identical_full_files": first == second,
        "stock_vermagic": vermagic(a.stock), "candidate_vermagic": vermagic(a.first),
        "stock_string_sections": stock_strings, "candidate_string_sections": candidate_strings,
        "string_sections_match": stock_strings == candidate_strings,
        "device_test": False, "signed": False,
    }
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    if not report["identical_full_files"]:
        raise SystemExit("Full module files differ")


if __name__ == "__main__":
    main()
