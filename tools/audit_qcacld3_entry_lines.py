#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Review source-line immediates in three QCACLD entry functions."""
import argparse
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from inspect_qcacld3_instructions import read_functions

FUNCTIONS = ("hdd_driver_load", "hdd_driver_unload", "wlan_hdd_cfg80211_testmode")
# QDF macros pass __LINE__ in these argument registers.
LINE_REGISTERS = {"__qdf_wake_lock_create": 3, "__qdf_wake_lock_destroy": 2,
                  "__qdf_mem_malloc": 2}


def call_sites(path):
    result = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        table = elf.get_section_by_name(".symtab")
        functions = {}
        for name in FUNCTIONS:
            syms = table.get_symbol_by_name(name) or []
            if len(syms) != 1:
                raise ValueError("Ambiguous function " + name)
            sym = syms[0]
            functions[name] = (sym["st_shndx"], sym["st_value"], sym["st_size"])
            result[name] = {"calls": {}, "body": elf.get_section(sym["st_shndx"]).data()
                            [sym["st_value"]:sym["st_value"] + sym["st_size"]]}
        for section in elf.iter_sections():
            if section["sh_type"] != "SHT_RELA":
                continue
            ranges = [(name, start, start + size) for name, (idx, start, size) in functions.items()
                      if section["sh_info"] == idx]
            if not ranges:
                continue
            for pos, info, add in struct.iter_unpack("<QQq", section.data()):
                if info & 0xffffffff != 283 or add:
                    continue
                owner = next(((name, start) for name, start, end in ranges if start <= pos < end), None)
                if owner is None:
                    continue
                target = table.get_symbol(info >> 32).name
                if target not in LINE_REGISTERS:
                    continue
                name, start = owner
                result[name]["calls"][pos - start] = target
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    sh, left = read_functions(args.stock, FUNCTIONS)
    ch, right = read_functions(args.candidate, FUNCTIONS)
    lc, rc = call_sites(args.stock), call_sites(args.candidate)
    results = {}
    for name in FUNCTIONS:
        a, b = left[name], right[name]
        if len(a) != len(b):
            raise ValueError("Different function sizes: " + name)
        lines, other = [], []
        for i, (x, y) in enumerate(zip(a, b)):
            if x == y:
                continue
            off = 4 * i
            reg = x & 31
            match = None
            if x & 0xffe0001f == 0x52800000 | reg and y & 0xffe0001f == 0x52800000 | reg:
                for delta in (4, 8):
                    target = lc[name]["calls"].get(off + delta)
                    if not target or target != rc[name]["calls"].get(off + delta) or LINE_REGISTERS[target] != reg:
                        continue
                    # Permit one intervening 32-bit store, which does not write the argument register.
                    middle = [struct.unpack_from("<I", obj[name]["body"], off + 4)[0]
                              for obj in (lc, rc)] if delta == 8 else []
                    if all(word & 0xffc0001f == 0xb900001f for word in middle):
                        match = target
                        break
            if match:
                lines.append({"offset": off, "call": match, "register": reg,
                              "stock_line": (x >> 5) & 0xffff, "candidate_line": (y >> 5) & 0xffff})
            else:
                other.append({"offset": off, "stock": f"{x:08x}", "candidate": f"{y:08x}"})
        results[name] = {"source_line_arguments": lines, "other_masked_word_differences": other}
    print(json.dumps({"scope": "Only selected functions. Relocation fields are zeroed. "
                      "QDF line argument roles are inferred from local QDF macros.",
                      "stock_sha256": sh, "candidate_sha256": ch, "functions": results}, indent=2))


if __name__ == "__main__":
    main()
