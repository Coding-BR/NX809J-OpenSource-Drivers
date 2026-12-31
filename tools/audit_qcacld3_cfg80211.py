#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Audit the scoped cfg80211 exports used by QCACLD3, including known differences."""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection

from assemble_source_module_symvers import module_exports, versions
from compare_module_kcfi import inspect as kcfi
from compare_qcacld3_relocations import read_elf


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()



def prove_bitrate_table(stock, candidate, old, new):
    """Resolve only the observed six-entry, bounds-checked ARM64 bitrate table."""
    name = "cfg80211_calculate_bitrate"
    a, b = old["explanations"].get(name, []), new["explanations"].get(name, [])
    if len(a) != 1 or len(b) != 1 or a[0][0] != b[0][0]:
        return None
    x, y = a[0][1], b[0][1]
    if len(x) != len(y):
        return None
    offsets = [[], []]
    for left, right in zip(x, y):
        if left[:2] != right[:2]:
            return None
        if left[0] in (0x15c, 0x160):
            if left[1] != {0x15c: 275, 0x160: 277}[left[0]]:
                return None
            for i, row in enumerate((left, right)):
                target = ast.literal_eval(row[2])
                if len(target) != 3 or target[:2] != ("unresolved", ".rodata"):
                    return None
                offsets[i].append(target[2])
        elif left != right or ast.literal_eval(left[2])[0] == "unresolved":
            return None
    if any(len(o) != 2 or o[0] != o[1] for o in offsets):
        return None
    # The instruction sequence loads a byte, bounds it to 0..5, checks a
    # validity bitmask and indexes an array of six 64-bit values.
    guard = bytes.fromhex("091840393f1500f1480400542a0780524a25c91aea0300360a0000904a010091497969f8")
    tables = []
    for path, locations in zip((stock, candidate), offsets):
        base = locations[0]
        with path.open("rb") as f:
            elf = ELFFile(f)
            sym = [s for s in elf.get_section_by_name(".symtab").iter_symbols()
                   if s.name == name and isinstance(s["st_shndx"], int)]
            if len(sym) != 1:
                return None
            sym = sym[0]
            code = elf.get_section(sym["st_shndx"]).data()[sym["st_value"]:sym["st_value"]+sym["st_size"]]
            if code[0x144:0x168] != guard:
                return None
            section = elf.get_section_by_name(".rodata")
            idx = elf.get_section_index(".rodata")
            if base < 0 or base + 48 > section["sh_size"]:
                return None
            for rel in elf.iter_sections():
                if isinstance(rel, RelocationSection) and rel["sh_info"] == idx:
                    if any(base <= r["r_offset"] < base + 48 for r in rel.iter_relocations()):
                        return None
            tables.append(section.data()[base:base+48])
    if tables[0] != tables[1]:
        return None
    return dict(bytes=48, entries=6, element_bytes=8, sha256=hashlib.sha256(tables[0]).hexdigest(),
                stock_offset=offsets[0][0], candidate_offset=offsets[1][0],
                scope="Exact bounded table bytes without relocations; matching function bytes and all other direct references.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock-dir", "candidate", "kernel-source", "source-manifest", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    manifest = json.loads(a.source_manifest.read_text())
    for row in manifest["files"]:
        if sha(a.kernel_source / row["path"]) != row["sha256"]:
            raise SystemExit("Source hash mismatch: " + row["path"])
    stock = a.stock_dir / "cfg80211.ko"
    qca = a.stock_dir / "qca_cld3_peach_v2.ko"
    wanted = versions(qca, "--show-modversions")
    old = {n: (c, k, ns) for n, c, k, ns in module_exports(stock)}
    new = {n: (c, k, ns) for n, c, k, ns in module_exports(a.candidate)}
    names = sorted(wanted.keys() & old.keys())
    if len(names) != 43:
        raise SystemExit("Unexpected cfg80211 import count")
    old_elf = read_elf(stock, ["cfg80211_calculate_bitrate"])
    new_elf = read_elf(a.candidate, ["cfg80211_calculate_bitrate"])
    x, y = old_elf["funcs"], new_elf["funcs"]
    table_proof = prove_bitrate_table(stock, a.candidate, old_elf, new_elf)
    sx, sy = kcfi(stock), kcfi(a.candidate)
    rows = {}
    for n in names:
        if n not in new or old[n] != new[n] or wanted[n] != new[n][0]:
            raise SystemExit("Export mismatch: " + n)
        direct = (n in x and n in y and Counter(x[n]) == Counter(y[n])
                  and all(not r[3] for r in x[n]))
        rows[n] = dict(crc=new[n][0], kind=new[n][1], namespace=new[n][2],
                       kcfi_match=bool(sx.get(n) and sx.get(n) == sy.get(n)),
                       direct_match=direct,
                       table_resolved_match=bool(n == "cfg80211_calculate_bitrate" and table_proof))
    report = dict(state="offline_partial_source_provider", stock_sha256=sha(stock),
                  candidate_sha256=sha(a.candidate), qca_sha256=sha(qca),
                  source_manifest_sha256=sha(a.source_manifest), symbols=rows,
                  direct_matches=sum(r["direct_match"] for r in rows.values()),
                  kcfi_matches=sum(r["kcfi_match"] for r in rows.values()),
                  resolved_matches=sum(r["direct_match"] or r["table_resolved_match"] for r in rows.values()),
                  bitrate_table_proof=table_proof,
                  hardware_tested=False,
                  scope="Export CRC/class/namespace, direct function bytes/relocations and one bounded table. Full cfg80211 equivalence is unverified.")
    with a.output.open("x") as f:
        json.dump(report, f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
