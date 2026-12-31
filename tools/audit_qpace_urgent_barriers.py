#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Inspect direct ARM64 barriers, paired stores and calls in QPaCE functions."""
import argparse
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile

FUNCTIONS = ("qpace_urgent_compress", "qpace_urgent_decompress", "writel", "readl")


def inspect(path):
    result = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64" and elf.little_endian
        symbols = elf.get_section_by_name(".symtab")
        funcs = [s for s in symbols.iter_symbols()
                 if s["st_info"]["type"] == "STT_FUNC" and isinstance(s["st_shndx"], int)]
        by_addr = {(s["st_shndx"], s["st_value"]): s.name for s in funcs}
        for name in FUNCTIONS:
            matches = [s for s in funcs if s.name == name]
            assert len(matches) == 1, (name, len(matches))
            sym = matches[0]
            section_index, start = sym["st_shndx"], sym["st_value"]
            section = elf.get_section(section_index)
            code = section.data()[start:start + sym["st_size"]]
            assert len(code) % 4 == 0
            relocations = {}
            for relsec in elf.iter_sections():
                if relsec["sh_type"] != "SHT_RELA" or relsec["sh_info"] != section_index:
                    continue
                table = elf.get_section(relsec["sh_link"])
                for rel in relsec.iter_relocations():
                    if rel["r_info_type"] == 283:  # R_AARCH64_CALL26
                        target = table.get_symbol(rel["r_info_sym"])
                        relocations[rel["r_offset"]] = target.name or by_addr.get(
                            (target["st_shndx"], target["st_value"] + rel["r_addend"]), "unresolved")
            events = []
            for offset in range(0, len(code), 4):
                word, = struct.unpack_from("<I", code, offset)
                event = None
                if word & 0xfffff0ff == 0xd50330bf:
                    event = f"dmb option 0x{(word >> 8) & 15:x}"
                elif word & 0xffc00000 == 0xa9000000 and (word >> 5) & 31 != 31:
                    event = "64-bit paired store, non-SP base"
                elif word & 0xfc000000 == 0x94000000:
                    delta = word & 0x3ffffff
                    if delta & 0x2000000:
                        delta -= 0x4000000
                    target = relocations.get(start + offset) or by_addr.get(
                        (section_index, start + offset + 4 * delta), "unresolved")
                    event = "call " + target
                if event:
                    events.append({"offset": hex(offset), "event": event})
            result[name] = events
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps({"stock": inspect(args.stock), "candidate": inspect(args.candidate),
                      "scope": "Static instruction inventory only. Non-SP paired stores "
                               "are not automatically MMIO. Calls are not recursively expanded."},
                     indent=2))


if __name__ == "__main__":
    main()
