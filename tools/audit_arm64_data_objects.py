#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare named AArch64 module data objects and their relocation targets."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection

# AArch64 data relocations with a fixed-width field (AAELF64).
WIDTHS = {257: 8, 258: 4, 259: 2, 260: 8, 261: 4, 262: 2}
SECTIONS = {".data", ".bss", ".rodata", ".ref.data", ".init.data", ".exit.data",
            ".data..read_mostly", ".data..ro_after_init", ".data..percpu"}
STRING_SECTIONS = {".rodata.str", ".rodata.str1.1"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inspect(path):
    with Path(path).open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian or elf["e_type"] != "ET_REL":
            raise ValueError("Expected little-endian AArch64 relocatable ELF")
        symtab = elf.get_section_by_name(".symtab")
        if not symtab:
            raise ValueError("Missing symbol table")
        symbols = list(symtab.iter_symbols())
        sections = list(elf.iter_sections())
        objects, starts, ranges = defaultdict(list), defaultdict(lambda: defaultdict(set)), defaultdict(list)
        for sym in symbols:
            idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
            if not isinstance(idx, int) or not sym.name or not size:
                continue
            kind = sym["st_info"]["type"]
            if kind not in {"STT_FUNC", "STT_OBJECT"}:
                continue
            starts[idx][start].add((kind, sym.name))
            ranges[idx].append((start, size, kind, sym.name))
            sec = sections[idx]
            if kind == "STT_OBJECT" and sec.name in SECTIONS and sec["sh_flags"] & 2:
                objects[sym.name].append((idx, start, size))

        def target(sym, addend):
            idx = sym["st_shndx"]
            if not isinstance(idx, int):
                return ["external", sym.name, addend] if sym.name else None
            offset = sym["st_value"] + addend
            sec = sections[idx]
            kind = sym["st_info"]["type"]
            if kind in {"STT_FUNC", "STT_OBJECT"} and sym.name and 0 <= addend < max(1, sym["st_size"]):
                return [kind, sym.name, addend]
            if sec.name in STRING_SECTIONS:
                data = sec.data()
                end = data.find(b"\0", offset) if 0 <= offset < len(data) else -1
                return ["string", data[offset:end].hex()] if end >= offset >= 0 else None
            names = starts[idx].get(offset)
            if names:
                return ["symbols", sorted(names)]
            matches = [(k, n, offset - s) for s, size, k, n in ranges[idx] if s <= offset < s + size]
            return ["symbols", sorted(matches)] if matches else None

        relocations = defaultdict(list)
        for sec in sections:
            if not isinstance(sec, RelocationSection):
                continue
            idx = sec["sh_info"]
            if sections[idx].name not in SECTIONS:
                continue
            if not sec.is_RELA():
                raise ValueError("Unsupported implicit-addend relocations in " + sections[idx].name)
            table = elf.get_section(sec["sh_link"])
            for rel in sec.iter_relocations():
                typ = rel["r_info_type"]
                relocations[idx].append((rel["r_offset"], typ,
                                         target(table.get_symbol(rel["r_info_sym"]), rel["r_addend"])))
        for entries in relocations.values():
            entries.sort(key=lambda x: x[0])

        result = defaultdict(list)
        for name, locations in objects.items():
            for idx, start, size in locations:
                sec = sections[idx]
                data = bytearray(sec.data()[start:start + size])
                if len(data) != size:
                    raise ValueError("Object outside section: " + name)
                refs, unknown, occupied = [], [], set()
                for off, typ, identity in relocations[idx]:
                    width = WIDTHS.get(typ)
                    if off >= start + size or (width and off + width <= start) or (not width and off < start):
                        continue
                    relative = off - start
                    if not width or relative < 0 or relative + width > size:
                        unknown.append([relative, typ, "unsupported or overlapping"])
                        continue
                    if any(i in occupied for i in range(relative, relative + width)):
                        raise ValueError("Overlapping relocations in " + name)
                    occupied.update(range(relative, relative + width))
                    if identity is None:
                        unknown.append([relative, typ, "anonymous target"])
                    refs.append([relative, typ, identity])
                    data[relative:relative + width] = bytes(width)
                result[name].append({"size": size, "writable": bool(sec["sh_flags"] & 1),
                                     "nobits": sec["sh_type"] == "SHT_NOBITS",
                                     "data_sha256": sha(data), "refs": refs, "unknown": unknown})
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--focus", action="append", default=[], help="Include relocation targets for this object")
    args = parser.parse_args()
    stock, candidate = inspect(args.stock), inspect(args.candidate)
    rows = []
    for name in sorted(stock.keys() | candidate.keys()):
        a, b = stock.get(name, []), candidate.get(name, [])
        row = {"name": name, "stock_sizes": sorted(x["size"] for x in a),
               "candidate_sizes": sorted(x["size"] for x in b)}
        if not a or not b:
            status = "candidate_only" if not a else "stock_only"
        elif len(a) != 1 or len(b) != 1:
            status = "duplicate_name_review"
        else:
            x, y = a[0], b[0]
            if x["size"] != y["size"]:
                status = "size_changed"
            elif x["unknown"] or y["unknown"]:
                status = "unresolved_reference"
            elif x["writable"] != y["writable"] or x["nobits"] != y["nobits"]:
                status = "storage_changed"
            elif x["data_sha256"] != y["data_sha256"] and x["refs"] != y["refs"]:
                status = "data_and_reference_changed"
            elif x["data_sha256"] != y["data_sha256"]:
                status = "data_changed"
            elif x["refs"] != y["refs"]:
                status = "reference_changed"
            else:
                status = "normalized_match"
        row["status"] = status
        if name in args.focus:
            row["stock"] = a
            row["candidate"] = b
        rows.append(row)
    print(json.dumps({"scope": "Named objects in selected allocated data sections. Fixed-width relocations "
                     "are compared by target identity. Referenced function bodies and referenced object "
                     "contents require separate checks. Anonymous targets and duplicate names require review.",
                      "stock_sha256": sha(args.stock.read_bytes()),
                      "candidate_sha256": sha(args.candidate.read_bytes()),
                      "counts": dict(sorted(Counter(row["status"] for row in rows).items())),
                      "objects": rows}, indent=2))


if __name__ == "__main__":
    main()
