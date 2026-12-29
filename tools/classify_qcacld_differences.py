#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Classify QCACLD instruction differences without assuming immediates are line numbers."""
import argparse
from collections import Counter, defaultdict
from hashlib import file_digest
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from compare_qcacld3_relocations import RELOC_WIDTHS


def read(path):
    with path.open("rb") as f:
        digest = file_digest(f, "sha256").hexdigest()
        f.seek(0)
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected AArch64 relocatable ELF")
        sections = list(elf.iter_sections())
        symtab = elf.get_section_by_name(".symtab")
        strings = sections[symtab["sh_link"]].data()
        functions = defaultdict(list)
        for n, info, _, idx, start, size in struct.iter_unpack("<IBBHQQ", symtab.data()):
            if info & 15 == 2 and size and idx < len(sections) and sections[idx]["sh_flags"] & 4:
                name = strings[n:strings.index(b"\0", n)].decode()
                functions[idx].append((start, size, name))
        rels = defaultdict(list)
        for sec in sections:
            if sec["sh_type"] == "SHT_RELA" and sec["sh_info"] in functions:
                rels[sec["sh_info"]].extend((p, info & 0xffffffff)
                    for p, info, _ in struct.iter_unpack("<QQq", sec.data()))
        from bisect import bisect_left
        result = defaultdict(list)
        for idx, entries in functions.items():
            reloc = sorted(rels[idx])
            data = sections[idx].data()
            for start, size, name in entries:
                body = bytearray(data[start:start + size])
                unknown = size % 4 != 0 or len(body) != size
                for pos, typ in reloc[bisect_left(reloc, (start,)):bisect_left(reloc, (start + size,))]:
                    width = RELOC_WIDTHS.get(typ)
                    if width is None or pos - start + width > size:
                        unknown = True
                    elif width:
                        body[pos-start:pos-start+width] = bytes(width)
                result[name].append((bytes(body), unknown))
        return digest, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--review-list", type=Path,
                        help="Write names and sizes requiring further instruction review")
    args = parser.parse_args()
    ah, a = read(args.stock)
    bh, b = read(args.candidate)
    counts, examples, review = Counter(), [], {}
    for name in sorted(a.keys() | b.keys()):
        x, y = a.get(name, []), b.get(name, [])
        if not x or not y:
            status = "missing"
        elif len(x) != 1 or len(y) != 1:
            status = "duplicate"
        elif len(x[0][0]) != len(y[0][0]):
            status = "size"
        elif x[0][1] or y[0][1]:
            status = "unsupported_relocation"
        elif x[0][0] == y[0][0]:
            status = "same_masked_bytes"
        else:
            aa = struct.iter_unpack("<I", x[0][0])
            bb = struct.iter_unpack("<I", y[0][0])
            diffs = [(i * 4, u, v) for i, ((u,), (v,)) in enumerate(zip(aa, bb)) if u != v]
            # MOVZ/MOVK immediate changes only. Their semantic role needs review.
            immediate = all((u & 0x7f800000) in (0x52800000, 0x72800000)
                            and (u & ~0x1fffe0) == (v & ~0x1fffe0) for _, u, v in diffs)
            status = "mov_immediate_only" if immediate else "other_instruction_changes"
            if immediate:
                examples.append({"name": name, "changes": [[off, (u >> 5) & 0xffff,
                                 (v >> 5) & 0xffff] for off, u, v in diffs[:8]]})
        counts[status] += 1
        if status not in ("same_masked_bytes", "mov_immediate_only"):
            review[name] = {"category": status, "stock_sizes": [len(v[0]) for v in x],
                            "candidate_sizes": [len(v[0]) for v in y]}
            if status == "other_instruction_changes":
                review[name]["first_changed_words"] = [
                    {"offset": off, "stock": f"0x{u:08x}", "candidate": f"0x{v:08x}"}
                    for off, u, v in diffs[:8]]
    if args.review_list:
        args.review_list.write_text(json.dumps({
            "scope": "Instruction review only. Relocation destinations are not compared.",
            "stock_sha256": ah, "candidate_sha256": bh, "functions": review,
        }, indent=2) + "\n")
    print(json.dumps({"scope": "Relocation fields zeroed. Equal masked bytes do not establish equal "
                     "relocation targets. MOV immediate changes require semantic review.",
                      "stock_sha256": ah, "candidate_sha256": bh, "counts": dict(sorted(counts.items())),
                      "mov_immediate_examples": examples}, indent=2))


if __name__ == "__main__":
    main()
