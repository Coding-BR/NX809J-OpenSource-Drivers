#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read the station-list offsets passed by hdd_open_adapter on ARM64."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile


def read(path):
    with path.open("rb") as f:
        digest = file_digest(f, "sha256").hexdigest()
        f.seek(0)
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64 relocatable ELF")
        table = elf.get_section_by_name(".symtab")
        funcs = table.get_symbol_by_name("hdd_open_adapter") or []
        if len(funcs) != 1:
            raise ValueError("Ambiguous adapter initializer")
        fn = funcs[0]
        idx, start, size = fn["st_shndx"], fn["st_value"], fn["st_size"]
        data = elf.get_section(idx).data()
        offsets = []
        for sec in elf.iter_sections():
            if sec["sh_type"] != "SHT_RELA" or sec["sh_info"] != idx:
                continue
            for pos, info, add in struct.iter_unpack("<QQq", sec.data()):
                if not start <= pos < start + size or info & 0xffffffff != 283:
                    continue
                if table.get_symbol(info >> 32).name != "hdd_sta_info_init":
                    continue
                mov, add_insn = struct.unpack_from("<II", data, pos - 8)
                # This compiler emits MOVZ W8, #offset; ADD X0, X24, X8.
                if mov & 0xffe0001f != 0x52800008 or add_insn != 0x8b080300 or add:
                    raise ValueError("Unrecognized station-list argument sequence")
                offsets.append((pos - start, (mov >> 5) & 0xffff))
        if len(offsets) != 2:
            raise ValueError("Expected two station-list initializations")
    return {"sha256": digest, "list_offsets": [v for _, v in sorted(offsets)]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = read(a.stock), read(a.candidate)
    print(json.dumps({
        "scope": "Direct ARM64 argument instructions before hdd_sta_info_init in hdd_open_adapter.",
        "stock": stock, "candidate": candidate,
        "candidate_minus_stock": [b - a for a, b in zip(stock["list_offsets"], candidate["list_offsets"])],
        "limitation": "The adapter register and field identities are inferred from the candidate source. Stock type sizes are not available.",
    }, indent=2))


if __name__ == "__main__":
    main()
