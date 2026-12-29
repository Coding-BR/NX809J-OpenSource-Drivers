#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""List direct call relocations and selected words in named AArch64 functions."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("module", type=Path)
    parser.add_argument("--function", action="append", required=True)
    parser.add_argument("--word-offset", type=lambda x: int(x, 0), action="append", default=[])
    args = parser.parse_args()
    with args.module.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise SystemExit("Expected little-endian AArch64")
        symtab = elf.get_section_by_name(".symtab")
        calls = {}
        for section in elf.iter_sections():
            if not isinstance(section, RelocationSection) or not section.is_RELA():
                continue
            if not elf.get_section(section["sh_info"])["sh_flags"] & 4:
                continue
            table = elf.get_section(section["sh_link"])
            for rel in section.iter_relocations():
                if rel["r_info_type"] in (282, 283):
                    sym = table.get_symbol(rel["r_info_sym"])
                    calls.setdefault(section["sh_info"], []).append(
                        (rel["r_offset"], sym.name, rel["r_addend"], rel["r_info_type"]))
        result = {}
        for name in args.function:
            matches = [s for s in symtab.get_symbol_by_name(name) or []
                       if s["st_info"]["type"] == "STT_FUNC" and isinstance(s["st_shndx"], int)]
            if len(matches) != 1:
                raise SystemExit(f"Expected one function named {name}, found {len(matches)}")
            sym = matches[0]
            idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
            code = elf.get_section(idx).data()[start:start + size]
            words = {}
            for offset in args.word_offset:
                if offset < 0 or offset % 4 or offset + 4 > size:
                    continue
                words[hex(offset)] = hex(struct.unpack_from("<I", code, offset)[0])
            result[name] = {"size": size, "words": words,
                            "direct_call_relocations": [
                                {"offset": hex(pos - start), "symbol": target,
                                 "addend": addend, "type": typ}
                                for pos, target, addend, typ in sorted(calls.get(idx, []))
                                if start <= pos < start + size]}
    print(json.dumps({"sha256": hashlib.sha256(args.module.read_bytes()).hexdigest(),
                      "functions": result}, indent=2))


if __name__ == "__main__":
    main()
