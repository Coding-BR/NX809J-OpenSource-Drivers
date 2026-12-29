#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected AArch64 instruction words after masking direct relocations."""
import argparse
from difflib import SequenceMatcher
from hashlib import file_digest
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile

from compare_qcacld3_relocations import RELOC_WIDTHS


def read_functions(path, selected):
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
        stream.seek(0)
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected a little-endian AArch64 relocatable ELF")
        sections = list(elf.iter_sections())
        symtab = elf.get_section_by_name(".symtab")
        strings = sections[symtab["sh_link"]].data()
        found = {}
        for name, info, _, idx, start, size in struct.iter_unpack("<IBBHQQ", symtab.data()):
            label = strings[name:strings.index(b"\0", name)].decode()
            if label not in selected or info & 15 != 2 or not size or idx >= len(sections):
                continue
            if label in found or size % 4:
                raise ValueError("Ambiguous or unaligned function: " + label)
            body = bytearray(sections[idx].data()[start:start + size])
            if len(body) != size:
                raise ValueError("Invalid function extent: " + label)
            found[label] = (idx, start, body)
        for section in sections:
            if section["sh_type"] != "SHT_RELA" or section["sh_entsize"] != 24:
                continue
            for idx, start, body in found.values():
                if section["sh_info"] != idx:
                    continue
                for pos, info, _ in struct.iter_unpack("<QQq", section.data()):
                    if not start <= pos < start + len(body):
                        continue
                    width = RELOC_WIDTHS.get(info & 0xffffffff)
                    if width is None or pos - start + width > len(body):
                        raise ValueError("Unsupported relocation in selected function")
                    body[pos - start:pos - start + width] = b"\0" * width
        words = {name: [v[0] for v in struct.iter_unpack("<I", body)]
                 for name, (_, _, body) in found.items()}
        return digest, words


def describe(word):
    result = {"word": f"0x{word:08x}"}
    # MOVZ with a zero shift, commonly emitted for source line arguments.
    if word & 0x7fe00000 == 0x52800000:
        result["movz_register"] = word & 31
        result["movz_immediate"] = (word >> 5) & 0xffff
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--function", action="append", required=True)
    args = parser.parse_args()
    stock_hash, stock = read_functions(args.stock, args.function)
    candidate_hash, candidate = read_functions(args.candidate, args.function)
    results = {}
    for name in args.function:
        if name not in stock or name not in candidate:
            results[name] = {"present": [name in stock, name in candidate]}
            continue
        a, b = stock[name], candidate[name]
        changes = []
        for kind, i, j, k, l in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if kind != "equal":
                changes.append({"kind": kind, "stock_offset": i * 4, "candidate_offset": k * 4,
                                "stock_words": [describe(w) for w in a[i:j][:8]],
                                "candidate_words": [describe(w) for w in b[k:l][:8]],
                                "word_counts": [j - i, l - k]})
        results[name] = {"sizes": [len(a) * 4, len(b) * 4], "change_groups": len(changes),
                         "first_changes": changes[:16]}
    print(json.dumps({"scope": "Relocation fields are zeroed in full. Differences may include layout and source line numbers.",
                      "stock_sha256": stock_hash, "candidate_sha256": candidate_hash,
                      "functions": results}, indent=2))


if __name__ == "__main__":
    main()
