#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Identify functions differing only in known QDF source-line arguments."""
import argparse
from bisect import bisect_left
from collections import defaultdict
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from classify_qcacld_differences import read

# The QDF declarations and macros pass __LINE__ in these registers.
LINE_REGISTER = {"__qdf_mem_malloc": 2, "__qdf_wake_lock_create": 3,
                 "__qdf_wake_lock_destroy": 2}


def call_sites(path):
    result = defaultdict(list)
    with path.open("rb") as f:
        elf = ELFFile(f)
        sections = list(elf.iter_sections())
        table = elf.get_section_by_name(".symtab")
        symbol_names = [sym.name for sym in table.iter_symbols()]
        ranges, calls = defaultdict(list), defaultdict(list)
        for sym in table.iter_symbols():
            idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
            if (isinstance(idx, int) and size and sym.name and sym["st_info"]["type"] == "STT_FUNC"
                    and sections[idx]["sh_flags"] & 4):
                ranges[idx].append((start, size, sym.name))
        for sec in sections:
            idx = sec["sh_info"]
            if sec["sh_type"] != "SHT_RELA" or idx not in ranges:
                continue
            if sections[sec["sh_link"]].name != ".symtab":
                raise ValueError("Unexpected relocation symbol table")
            for pos, info, add in struct.iter_unpack("<QQq", sec.data()):
                if info & 0xffffffff == 283 and add == 0:
                    name = symbol_names[info >> 32]
                    if name in LINE_REGISTER:
                        calls[idx].append((pos, name))
        for idx, rows in ranges.items():
            sites = sorted(calls[idx])
            positions = [pos for pos, _ in sites]
            for start, size, name in rows:
                result[name].append({pos - start: target for pos, target in
                    sites[bisect_left(positions, start):bisect_left(positions, start + size)]})
    return result


def audit(stock, candidate):
    ah, a = read(stock)
    bh, b = read(candidate)
    ca, cb = call_sites(stock), call_sites(candidate)
    matches = {}
    for name in sorted(a.keys() & b.keys()):
        x, y = a[name], b[name]
        if (len(x) != 1 or len(y) != 1 or len(ca[name]) != 1 or len(cb[name]) != 1
                or x[0][1] or y[0][1]):
            continue
        u, v = x[0][0], y[0][0]
        if len(u) != len(v) or len(u) % 4 or u == v:
            continue
        differences = [(4 * i, p, q) for i, ((p,), (q,)) in
                       enumerate(zip(struct.iter_unpack("<I", u), struct.iter_unpack("<I", v))) if p != q]
        lines = []
        for pos, p, q in differences:
            reg = p & 31
            if p & 0xffe00000 != 0x52800000 or (p & ~0x1fffe0) != (q & ~0x1fffe0):
                break
            target = None
            for distance in (4, 8):
                target = ca[name][0].get(pos + distance)
                if not target or target != cb[name][0].get(pos + distance) or LINE_REGISTER[target] != reg:
                    target = None
                    continue
                if distance == 8 and any(struct.unpack_from("<I", body, pos + 4)[0] & 0xffc0001f
                                         != 0xb900001f for body in (u, v)):
                    target = None
                    continue
                break
            if not target:
                break
            lines.append(dict(offset=pos, call=target, stock_line=(p >> 5) & 0xffff,
                              candidate_line=(q >> 5) & 0xffff))
        else:
            if lines:
                matches[name] = lines
    return dict(stock_sha256=ah, candidate_sha256=bh, function_count=len(matches), functions=matches,
                limitation="Only functions whose masked byte differences are MOVZ line arguments "
                           "immediately before known QDF calls are included. Other references are not compared.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    with args.output.open("x") as f:
        json.dump(audit(args.stock, args.candidate), f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
