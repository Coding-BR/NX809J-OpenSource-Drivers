#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Locate direct ELF references to selected IOMMU symbols in WLAN modules."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import file_digest
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile

TARGETS = ("cnss_smmu_get_domain", "iommu_iova_to_phys",
           "qcom_iommu_get_mappings_configuration")


def inspect(path):
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
        stream.seek(0)
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected a little-endian AArch64 relocatable ELF")
        sections = list(elf.iter_sections())
        symidx = elf.get_section_index(".symtab")
        symtab = sections[symidx]
        if symtab["sh_entsize"] != 24:
            raise ValueError("Unexpected ELF symbol size")
        strings = sections[symtab["sh_link"]].data()
        names, ranges = [], defaultdict(list)
        for name, info, _, idx, start, size in struct.iter_unpack("<IBBHQQ", symtab.data()):
            label = strings[name:strings.index(b"\0", name)].decode()
            names.append(label)
            if info & 15 == 2 and size and idx < len(sections) and sections[idx]["sh_flags"] & 4:
                ranges[idx].append((start, size, label))
        starts = {}
        for idx, rows in ranges.items():
            rows.sort()
            starts[idx] = [row[0] for row in rows]
        counts = {name: Counter() for name in TARGETS}
        for section in sections:
            idx = section["sh_info"]
            if section["sh_type"] != "SHT_RELA" or section["sh_link"] != symidx or idx not in ranges:
                continue
            if section["sh_entsize"] != 24:
                raise ValueError("Unexpected ELF relocation size")
            for pos, info, _ in struct.iter_unpack("<QQq", section.data()):
                name = names[info >> 32]
                if name not in counts:
                    continue
                index = bisect_right(starts[idx], pos) - 1
                owner = "<unknown>"
                if index >= 0:
                    start, size, label = ranges[idx][index]
                    if pos < start + size:
                        owner = label
                counts[name][owner] += 1
        return {"sha256": digest, "references": {name: dict(sorted(rows.items()))
                                                  for name, rows in counts.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", action="append", required=True, metavar="LABEL=PATH")
    args = parser.parse_args()
    result = {}
    for entry in args.module:
        label, path = entry.split("=", 1)
        if label in result:
            raise ValueError("Duplicate module label")
        result[label] = inspect(Path(path))
    print(json.dumps({"scope": "Direct ELF relocations in executable sections only", "modules": result}, indent=2))


if __name__ == "__main__":
    main()
