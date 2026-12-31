#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare bounded windows at paired anonymous IPA references."""
import argparse
import ast
from bisect import bisect_right
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from compare_qcacld3_relocations import RELOC_WIDTHS, digest, read_elf

WINDOW = 32


def rodata(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        sections = list(elf.iter_sections())
        index = elf.get_section_index(".rodata")
        blob = sections[index].data()
        symtab = elf.get_section_by_name(".symtab")
        symbols = list(symtab.iter_symbols())
        ranges = defaultdict(list)
        for sym in symbols:
            idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
            if isinstance(idx, int) and size and sym.name and sym["st_info"]["type"] in ("STT_FUNC", "STT_OBJECT"):
                ranges[idx].append((start, start + size, sym.name))
        for rows in ranges.values():
            rows.sort()
        starts = {i: [r[0] for r in rows] for i, rows in ranges.items()}

        def target(sym, add):
            idx, off = sym["st_shndx"], sym["st_value"] + add
            if idx == "SHN_UNDEF":
                return ("symbol", sym.name, add)
            if not isinstance(idx, int) or idx >= len(sections):
                return ("unresolved",)
            section = sections[idx]
            if section.name.startswith(".rodata.str"):
                data = section.data()
                end = data.find(b"\0", off) if 0 <= off < len(data) else -1
                if end >= 0:
                    return ("literal", data[off:end].hex())
            if sym.name and sym["st_info"]["type"] != "STT_SECTION":
                return ("symbol", sym.name, add)
            j = bisect_right(starts.get(idx, []), off) - 1
            if j >= 0 and off < ranges[idx][j][1]:
                start, _, name = ranges[idx][j]
                return ("symbol", name, off - start)
            return ("unresolved", section.name, off)

        rels = []
        for section in sections:
            if section["sh_type"] != "SHT_RELA" or section["sh_info"] != index:
                continue
            if sections[section["sh_link"]].name != ".symtab":
                raise ValueError("Unexpected relocation symbol table")
            for pos, info, add in struct.iter_unpack("<QQq", section.data()):
                rels.append((pos, info & 0xffffffff, target(symbols[info >> 32], add)))
        return blob, sorted(rels)


def window(blob, rels, start):
    if start < 0 or start + WINDOW > len(blob):
        return None
    data, refs, unresolved = bytearray(blob[start:start + WINDOW]), [], False
    for pos, typ, dst in rels:
        width = RELOC_WIDTHS.get(typ)
        if width is None:
            if start <= pos < start + WINDOW:
                unresolved = True
            continue
        if pos >= start + WINDOW or pos + width <= start:
            continue
        if pos < start or pos + width > start + WINDOW:
            unresolved = True
            continue
        data[pos - start:pos - start + width] = b"\0" * width
        refs.append((pos - start, typ, dst))
        unresolved |= dst[0] == "unresolved"
    return bytes(data), refs, unresolved


def compare(stock, candidate, report, names):
    if (digest(stock), digest(candidate)) != (report["stock_sha256"], report["candidate_sha256"]):
        raise ValueError("Comparison hashes do not match the supplied modules")
    a, b = read_elf(stock, names), read_elf(candidate, names)
    pairs = defaultdict(set)
    for name in names:
        x, y = a["explanations"][name], b["explanations"][name]
        if len(x) != 1 or len(y) != 1 or len(x[0][1]) != len(y[0][1]):
            continue
        for i, j in zip(x[0][1], y[0][1]):
            s, t = ast.literal_eval(i[2]), ast.literal_eval(j[2])
            if (i[:2] == j[:2] and len(s) == len(t) == 3 and
                    s[:2] == t[:2] == ("unresolved", ".rodata")):
                pairs[(s[2], t[2])].add(name)
    old, old_rels = rodata(stock)
    new, new_rels = rodata(candidate)
    results = []
    for (x, y), functions in sorted(pairs.items()):
        left, right = window(old, old_rels, x), window(new, new_rels, y)
        row = dict(stock_offset=x, candidate_offset=y, functions=sorted(functions))
        if left is None or right is None:
            row["status"] = "out_of_bounds"
        else:
            ld, lr, lu = left
            rd, rr, ru = right
            row.update(bytes_match=ld == rd, references_match=lr == rr,
                       unresolved_references=lu or ru,
                       stock_sha256=hashlib.sha256(ld).hexdigest(),
                       candidate_sha256=hashlib.sha256(rd).hexdigest())
            row["status"] = ("matching_window" if ld == rd and lr == rr and not (lu or ru)
                             else "requires_review")
        results.append(row)
    return dict(stock_sha256=report["stock_sha256"], candidate_sha256=report["candidate_sha256"],
                window_bytes=WINDOW, pairs=results,
                matching_windows=sum(r["status"] == "matching_window" for r in results),
                limitation="Only the first 32 bytes and contained relocations are compared. "
                           "A matching window does not prove the full object or its targets.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "report", "differences", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    result = compare(a.stock, a.candidate, json.loads(a.report.read_text()),
                     json.loads(a.differences.read_text()))
    with a.output.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
