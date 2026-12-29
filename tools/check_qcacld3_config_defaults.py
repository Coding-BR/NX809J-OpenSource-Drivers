#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the three reviewed cfg_parse instruction sites in this stock build."""
import argparse
import json
from pathlib import Path

from inspect_qcacld3_instructions import read_functions

STOCK_SHA256 = "e3c69b594beddb512a73f3e79df21f3f59a8b4037ebab7af013f9b5923c207c2"
SITES = (
    ("CFG_MAX_TX_POWER_FOR_BTC", 0x62c, 0xf2c00c89, 1204, "0x64"),
    ("CFG_ENABLE_SBS", 0x9a4, 0x392b235f, 2732, "false"),
    ("CFG_READ_MAC_ADDR_FROM_MAC_FILE", 0xa40, 0x79173359, 2941, "1"),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    sh, stock = read_functions(args.stock, ["cfg_parse"])
    ch, candidate = read_functions(args.candidate, ["cfg_parse"])
    if sh != STOCK_SHA256:
        raise ValueError("This site mapping applies only to the reviewed stock module")
    a, b = stock["cfg_parse"], candidate["cfg_parse"]
    sites = []
    for name, offset, expected, field_offset, value in SITES:
        sw, cw = a[offset // 4], b[offset // 4]
        if sw != expected:
            raise ValueError(f"Unexpected stock instruction at {offset:#x}")
        sites.append({"source_field": name, "cfg_values_offset_inferred": field_offset,
                      "cfg_parse_offset": hex(offset), "stock_word": f"{sw:08x}",
                      "candidate_word": f"{cw:08x}", "stock_default_inferred": value,
                      "words_match": sw == cw})
    print(json.dumps({"scope": "Field mapping inferred from candidate DWARF and stock disassembly. "
                     "Instruction matches do not establish complete behavior.",
                      "stock_sha256": sh, "candidate_sha256": ch, "sites": sites}, indent=2))


if __name__ == "__main__":
    main()
