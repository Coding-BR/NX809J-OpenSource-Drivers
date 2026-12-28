#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize named functions and raw bytes in the ICNSS2 candidate."""
import argparse
from collections import defaultdict
import json
import subprocess

from elftools.elf.elffile import ELFFile


def functions(path):
    result = defaultdict(list)
    with open(path, "rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        sections = {}
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            idx, size = sym["st_shndx"], sym["st_size"]
            if sym["st_info"]["type"] != "STT_FUNC" or not isinstance(idx, int) or not size:
                continue
            if idx not in sections:
                sections[idx] = elf.get_section(idx).data()
            start = sym["st_value"]
            result[sym.name].append(sections[idx][start:start + size])
    return {name: sorted(values) for name, values in result.items()}


def modinfo(path, key):
    value = subprocess.check_output(["modinfo", "-F", key, path], text=True).strip()
    return sorted(value.split(",")) if key == "depends" else sorted(value.splitlines())


p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--stock", required=True)
p.add_argument("--candidate", required=True)
args = p.parse_args()
a, b = functions(args.stock), functions(args.candidate)
shared = a.keys() & b.keys()
same = sorted(name for name in shared if a[name] == b[name])
report = {
    "stock_function_names": len(a), "candidate_function_names": len(b),
    "shared_function_names": len(shared), "raw_byte_identical_names": len(same),
    "stock_only": sorted(a.keys() - b.keys()), "candidate_only": sorted(b.keys() - a.keys()),
    "different_raw_bytes": sorted(shared - set(same)),
    "metadata": {key: modinfo(args.stock, key) == modinfo(args.candidate, key)
                 for key in ("name", "license", "depends", "alias", "vermagic")},
    "hardware_tested": False,
}
print(json.dumps(report, indent=2))
