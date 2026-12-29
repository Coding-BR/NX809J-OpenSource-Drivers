#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Resolve local ARM64 calls in a selected QCACLD instruction review list."""
import argparse
from bisect import bisect_left
from collections import defaultdict
from hashlib import file_digest
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from compare_qcacld3_relocations import RELOC_WIDTHS


def read(path, selected):
    with path.open("rb") as f:
        digest = file_digest(f, "sha256").hexdigest()
        f.seek(0)
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64 relocatable ELF")
        sections = list(elf.iter_sections())
        tab = elf.get_section_by_name(".symtab")
        names = sections[tab["sh_link"]].data()
        targets, functions = defaultdict(set), defaultdict(list)
        for n, info, _, idx, start, size in struct.iter_unpack("<IBBHQQ", tab.data()):
            if info & 15 != 2 or not size or idx >= len(sections):
                continue
            name = names[n:names.index(b"\0", n)].decode()
            targets[(idx, start)].add(name)
            if name in selected:
                functions[name].append((idx, start, size))
        rels = defaultdict(list)
        for sec in sections:
            if sec["sh_type"] == "SHT_RELA":
                for pos, info, _ in struct.iter_unpack("<QQq", sec.data()):
                    rels[sec["sh_info"]].append((pos, info & 0xffffffff))
        for rows in rels.values():
            rows.sort()
        positions = {idx: [v[0] for v in rows] for idx, rows in rels.items()}
        result = {}
        for name, rows in functions.items():
            if len(rows) != 1:
                continue
            idx, start, size = rows[0]
            if size % 4:
                continue
            body = bytearray(sections[idx].data()[start:start + size])
            entries = rels[idx][bisect_left(positions.get(idx, []), start):
                                bisect_left(positions.get(idx, []), start + size)]
            if any(RELOC_WIDTHS.get(typ) is None or pos - start + RELOC_WIDTHS[typ] > size
                   for pos, typ in entries):
                continue
            for pos, typ in entries:
                off, width = pos - start, RELOC_WIDTHS[typ]
                body[off:off + width] = bytes(width)
            calls = {}
            for off in range(0, size, 4):
                word = struct.unpack_from("<I", body, off)[0]
                if word & 0xfc000000 != 0x94000000:
                    continue
                imm = word & 0x03ffffff
                if imm & 0x02000000:
                    imm -= 0x04000000
                target = targets.get((idx, start + off + 4 * imm))
                if target:
                    calls[off] = sorted(target)
                    struct.pack_into("<I", body, off, 0x94000000)
            result[name] = (bytes(body), calls)
        return digest, result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--review-list", type=Path, required=True)
    a = p.parse_args()
    review = json.loads(a.review_list.read_text())["functions"]
    selected = {n for n, v in review.items() if v["category"] == "other_instruction_changes"}
    ah, left = read(a.stock, selected)
    bh, right = read(a.candidate, selected)
    matched = {}
    for name in sorted(selected & left.keys() & right.keys()):
        x, xc = left[name]
        y, yc = right[name]
        if x == y and xc and xc == yc:
            matched[name] = [{"offset": off, "targets": targets} for off, targets in sorted(xc.items())]
    print(json.dumps({
        "scope": "Selected equal-size instruction differences after relocation masking. Local BL targets must resolve to the same function names. Other direct relocations are not compared.",
        "stock_sha256": ah, "candidate_sha256": bh,
        "selected_count": len(selected), "local_call_only_count": len(matched),
        "functions": matched,
    }, indent=2))


if __name__ == "__main__":
    main()
