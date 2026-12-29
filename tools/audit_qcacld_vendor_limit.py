#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the QCACLD vendor-command table and configuration policy."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile


def inspect(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected AArch64 relocatable ELF")
        table = elf.get_section_by_name(".symtab")
        symbols = list(table.iter_symbols())
        ranges = defaultdict(list)
        for sym in symbols:
            idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
            if isinstance(idx, int) and size and sym.name and sym["st_info"]["type"] in ("STT_FUNC", "STT_OBJECT"):
                ranges[idx].append((start, start + size, sym.name))

        def target(sym, add):
            idx, off = sym["st_shndx"], sym["st_value"] + add
            if not isinstance(idx, int):
                return ["symbols", [(sym.name, add)]] if sym.name else ["unresolved", "external", add]
            if sym.name and sym["st_info"]["type"] in ("STT_FUNC", "STT_OBJECT") and 0 <= add < sym["st_size"]:
                return ["symbols", [(sym.name, add)]]
            names = sorted((name, off - start) for start, end, name in ranges[idx] if start <= off < end)
            return ["symbols", names] if names else ["unresolved", elf.get_section(idx).name, off]

        results = {}
        for name in ("hdd_wiphy_vendor_commands", "wlan_hdd_wifi_config_policy"):
            matches = table.get_symbol_by_name(name) or []
            if len(matches) != 1:
                raise ValueError("Expected one " + name)
            sym = matches[0]
            idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
            data = elf.get_section(idx).data()[start:start + size]
            refs = []
            for sec in elf.iter_sections():
                if sec["sh_type"] == "SHT_RELA" and sec["sh_info"] == idx:
                    for rel in sec.iter_relocations():
                        pos = rel["r_offset"] - start
                        if 0 <= pos < size:
                            refs.append([pos, rel["r_info_type"],
                                         target(symbols[rel["r_info_sym"]], rel["r_addend"])])
            results[name] = (data, sorted(refs))
        return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True, help="Compiled cfg80211 object or module")
    args = parser.parse_args()
    a, b = inspect(args.stock), inspect(args.candidate)
    rows = {}
    for name, (old, refs) in a.items():
        new, other_refs = b[name]
        rows[name] = {"stock_size": len(old), "candidate_size": len(new),
                      "stock_prefix_equal": old == new[:len(old)],
                      "raw_equal": old == new, "references_equal": refs == other_refs,
                      "reference_counts": [len(refs), len(other_refs)],
                      "first_byte_differences": [[i, x, y] for i, (x, y) in enumerate(zip(old, new))
                                                 if x != y][:16]}
    print(json.dumps({"scope": "Static table bytes and named relocation targets. Policy prefix "
                     "comparison excludes candidate-only attributes. No command handler runtime test.",
                      "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "tables": rows}, indent=2))


if __name__ == "__main__":
    main()
