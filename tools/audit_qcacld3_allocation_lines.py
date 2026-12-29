#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Identify byte differences limited to QDF allocation source-line arguments."""
import argparse
from collections import defaultdict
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
            raise ValueError("Expected little-endian AArch64 relocatable ELF")
        sections = list(elf.iter_sections())
        symtab = elf.get_section_by_name(".symtab")
        names = sections[symtab["sh_link"]].data()
        symbols = []
        functions = defaultdict(list)
        for n, info, _, idx, start, size in struct.iter_unpack("<IBBHQQ", symtab.data()):
            name = names[n:names.index(b"\0", n)].decode()
            symbols.append(name)
            if info & 15 == 2 and size and idx < len(sections) and sections[idx]["sh_flags"] & 4:
                functions[idx].append((start, size, name))
        rels = defaultdict(list)
        for sec in sections:
            if sec["sh_type"] == "SHT_RELA" and sec["sh_info"] in functions:
                for pos, info, _ in struct.iter_unpack("<QQq", sec.data()):
                    rels[sec["sh_info"]].append((pos, info & 0xffffffff, symbols[info >> 32]))
        from bisect import bisect_left
        result = defaultdict(list)
        for idx, rows in functions.items():
            data = sections[idx].data()
            entries = sorted(rels[idx])
            positions = [r[0] for r in entries]
            for start, size, name in rows:
                body = bytearray(data[start:start + size])
                lines = set()
                unknown = len(body) != size or size % 4 != 0
                for pos, typ, symbol in entries[bisect_left(positions, start):bisect_left(positions, start + size)]:
                    width = RELOC_WIDTHS.get(typ)
                    off = pos - start
                    if width is None or off + width > size:
                        unknown = True
                        continue
                    if typ == 283 and symbol == "__qdf_mem_malloc" and off >= 4:
                        word = struct.unpack_from("<I", body, off - 4)[0]
                        if word & 0xffe0001f == 0x52800002:
                            lines.add(off - 4)
                    body[off:off + width] = bytes(width)
                result[name].append((bytes(body), lines, unknown))
        return digest, result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    ah, left = read(a.stock)
    bh, right = read(a.candidate)
    matches = {}
    for name in sorted(left.keys() & right.keys()):
        x, y = left[name], right[name]
        if len(x) != 1 or len(y) != 1 or x[0][2] or y[0][2]:
            continue
        first, la, _ = x[0]
        second, lb, _ = y[0]
        if len(first) != len(second) or first == second:
            continue
        diffs = [(off, u, v) for off, ((u,), (v,)) in enumerate(
            zip(struct.iter_unpack("<I", first), struct.iter_unpack("<I", second))) if u != v]
        if not diffs or any(4 * off not in la & lb or u & ~0x1fffe0 != v & ~0x1fffe0
                            for off, u, v in diffs):
            continue
        matches[name] = [{"offset": 4 * off, "stock_line": (u >> 5) & 0xffff,
                          "candidate_line": (v >> 5) & 0xffff} for off, u, v in diffs]
    print(json.dumps({
        "scope": "Equal-sized functions with masked relocations and only MOVZ w2 differences immediately before calls to __qdf_mem_malloc. Direct relocation targets elsewhere are not compared.",
        "stock_sha256": ah, "candidate_sha256": bh,
        "function_count": len(matches), "functions": matches,
    }, indent=2))


if __name__ == "__main__":
    main()
