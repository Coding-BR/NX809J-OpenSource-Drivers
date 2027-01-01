#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check that jump-label normalization detects targeted ELF mutations."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import tempfile

from elftools.elf.elffile import ELFFile
from compare_fastrpc_jump_labels import normalize, WAIT


def mutation_offsets(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name(".symtab")
        wait, = symbols.get_symbol_by_name(WAIT)
        rel = elf.get_section_by_name(".rela__jump_table")
        text = elf.get_section(wait["st_shndx"])
        records = list(rel.iter_relocations())
        for i, item in enumerate(records):
            sym = symbols.get_symbol(item["r_info_sym"])
            pos = sym["st_value"] + item["r_addend"]
            if (item["r_offset"] % 16 == 0 and sym["st_shndx"] == wait["st_shndx"]
                    and wait["st_value"] <= pos < wait["st_value"] + wait["st_size"]):
                by_offset = {r["r_offset"]: j for j, r in enumerate(records)}
                off = item["r_offset"]
                base, stride = rel["sh_offset"], rel["sh_entsize"]
                return dict(site_instruction=text["sh_offset"] + pos,
                            target_addend=base + by_offset[off + 4] * stride + 16,
                            key_addend=base + by_offset[off + 8] * stride + 16)
    raise ValueError("Wait jump entry not found")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidate", required=True, type=Path)
    a = p.parse_args()
    original, _ = normalize(a.candidate)
    offsets = mutation_offsets(a.candidate)
    detected = []
    with tempfile.TemporaryDirectory() as directory:
        output = Path(directory) / "mutated.ko"
        for name, offset in offsets.items():
            data = bytearray(a.candidate.read_bytes())
            if name == "site_instruction":
                struct.pack_into("<I", data, offset, 0xd503203f)
            else:
                current, = struct.unpack_from("<q", data, offset)
                struct.pack_into("<q", data, offset, current + (4 if name == "target_addend" else 8))
            output.write_bytes(data)
            try:
                changed, _ = normalize(output)
                rejected = changed != original
            except ValueError:
                rejected = True
            if not rejected:
                raise AssertionError("Mutation was missed: " + name)
            detected.append(name)
    print(json.dumps(dict(candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          detected=detected, passed=len(detected), device_access=False), indent=2))


if __name__ == "__main__":
    main()
