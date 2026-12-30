#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Inspect the DWC3 online handler and the candidate's compiled VBUS layout."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess

from elftools.elf.elffile import ELFFile
from compare_ledtrig_functions import inspect


def handler(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name(".symtab").iter_symbols()
        symbol = next(s for s in symbols if s.name == "set_usb_online_fn")
        section = elf.get_section(symbol["st_shndx"])
        start, size = symbol["st_value"], symbol["st_size"]
        code = section.data()[start:start + size]
        words = struct.unpack("<" + "I" * (size // 4), code)
        # AArch64 STRB (unsigned immediate), using x20 as the base register.
        stores = [(i * 4, (word >> 10) & 0xfff)
                  for i, word in enumerate(words)
                  if word & 0xffc003e0 == 0x39000280]
        return {"size": size, "x20_byte_stores": stores, "words": words}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "object", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    stock, candidate = handler(a.stock), handler(a.candidate)
    layout = subprocess.check_output(["pahole", "-C", "dwc3_msm", str(a.object)],
                                     text=True, stderr=subprocess.DEVNULL)
    match = re.search(r"bool\s+vbus_active;\s*/\*\s*(\d+)\s+1\s*\*/", layout)
    if not match:
        raise SystemExit("Cannot find vbus_active in candidate DWARF")
    sf = inspect(a.stock)["set_usb_online_fn"]
    cf = inspect(a.candidate)["set_usb_online_fn"]
    differences = [i * 4 for i, (x, y) in enumerate(zip(stock["words"], candidate["words"])) if x != y]
    result = {
        "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
        "candidate_vbus_active_offset": int(match.group(1)),
        "stock_x20_byte_stores": stock["x20_byte_stores"],
        "candidate_x20_byte_stores": candidate["x20_byte_stores"],
        "stock_handler_size": stock["size"], "candidate_handler_size": candidate["size"],
        "different_instruction_offsets": differences,
        "normalized_internal_calls_match": sf["normalized_internal_calls_sha256"] == cf["normalized_internal_calls_sha256"],
        "external_branches_match": sf["external_branches"] == cf["external_branches"],
        "scope": "Static instruction and candidate layout comparison. Stock field name is inferred from its offset and use.",
    }
    a.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
