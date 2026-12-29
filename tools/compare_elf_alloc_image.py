#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare allocated ELF sections and their symbolic relocations."""
import argparse
from collections import Counter
from hashlib import file_digest, sha256
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile


def read(path):
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
        stream.seek(0)
        elf = ELFFile(stream)
        if elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected a little-endian relocatable ELF")
        sections = list(elf.iter_sections())
        allocated = {i for i, sec in enumerate(sections) if sec["sh_flags"] & 2}
        images = {}
        for i in allocated:
            sec = sections[i]
            if sec.name in images:
                raise ValueError("Duplicate allocated section " + sec.name)
            images[sec.name] = (sec["sh_type"], sec["sh_flags"], sec["sh_size"],
                                sec["sh_addralign"], None if sec["sh_type"] == "SHT_NOBITS"
                                else sha256(sec.data()).hexdigest())
        relocs = Counter()
        for sec in sections:
            if sec["sh_type"] != "SHT_RELA" or sec["sh_info"] not in allocated:
                continue
            tab = sections[sec["sh_link"]]
            symbols = {}
            for offset, info, addend in struct.iter_unpack("<QQq", sec.data()):
                index, kind = info >> 32, info & 0xffffffff
                if index not in symbols:
                    sym = tab.get_symbol(index)
                    idx = sym["st_shndx"]
                    location = sections[idx].name if isinstance(idx, int) and idx < len(sections) else str(idx)
                    symbols[index] = (sym.name, location, sym["st_value"], sym["st_info"]["type"])
                relocs[(sections[sec["sh_info"]].name, offset, kind, symbols[index], addend)] += 1
        return digest, images, relocs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", required=True, type=Path)
    parser.add_argument("--after", required=True, type=Path)
    args = parser.parse_args()
    ah, a, ar = read(args.before)
    bh, b, br = read(args.after)
    differing = sorted(name for name in a.keys() | b.keys() if a.get(name) != b.get(name))
    print(json.dumps({"scope": "Allocated section contents and symbolic RELA targets only. "
                      "Does not validate module signatures or runtime behavior.",
                      "before_sha256": ah, "after_sha256": bh,
                      "allocated_sections": [len(a), len(b)], "different_sections": differing,
                      "relocations": [sum(ar.values()), sum(br.values())],
                      "different_relocation_entries": sum((ar - br).values()) + sum((br - ar).values()),
                      "match": not differing and ar == br}, indent=2))


if __name__ == "__main__":
    main()
