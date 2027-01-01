#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AArch64 function bodies with symbolic relocations for zte_tpd."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import json
import hashlib
from pathlib import Path

from elftools.elf.elffile import ELFFile


def inspect(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        sections = list(elf.iter_sections())
        data = {i: sec.data() for i, sec in enumerate(sections)
                if sec["sh_flags"] & 2 and sec["sh_type"] != "SHT_NOBITS"}
        symbols = list(elf.get_section_by_name(".symtab").iter_symbols())
        ranges = defaultdict(list)
        functions = []
        for sym in symbols:
            idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
            kind = sym["st_info"]["type"]
            if isinstance(idx, int) and size and kind in ("STT_FUNC", "STT_OBJECT"):
                ranges[idx].append((start, start + size, sym.name, kind))
                if kind == "STT_FUNC":
                    functions.append((idx, start, size, sym.name))
        for entries in ranges.values():
            entries.sort()
        starts = {idx: [row[0] for row in entries] for idx, entries in ranges.items()}

        def locate(idx, offset):
            if idx not in ranges:
                return None
            pos = bisect_right(starts[idx], offset) - 1
            if pos >= 0:
                start, end, name, kind = ranges[idx][pos]
                if offset < end:
                    return name, offset - start, kind
            return None

        def base_target(sym, addend):
            idx, offset = sym["st_shndx"], sym["st_value"] + addend
            if not isinstance(idx, int):
                # Kbuild resolves this symbol only when linking the .ko.
                # Its symbolic identity is the same in the intermediate .o.
                if sym.name == "__this_module":
                    return "symbol", sym.name, addend
                return "external", sym.name, addend
            section = sections[idx].name
            if section in (".rodata.str1.1", "__ksymtab_strings"):
                raw = data[idx]
                end = raw.find(b"\0", offset)
                if 0 <= offset <= end:
                    return "string", raw[offset:end].hex()
            found = locate(idx, offset)
            if found:
                return "symbol", found[0], found[1]
            if sym.name and sym["st_info"]["type"] not in ("STT_SECTION", "STT_NOTYPE"):
                return "symbol", sym.name, addend
            return "section", section, offset

        relocations = defaultdict(dict)
        for sec in sections:
            if sec["sh_type"] == "SHT_RELA" and sec["sh_info"] in data:
                table = sections[sec["sh_link"]]
                for rel in sec.iter_relocations():
                    relocations[sec["sh_info"]][rel["r_offset"]] = (
                        rel["r_info_type"], table.get_symbol(rel["r_info_sym"]), rel["r_addend"])

        # LLVM emits anonymous arrays of code pointers in .rodata for switches.
        # Resolve only contiguous, unnamed ABS64 runs pointing to code or strings.
        tables = {}
        rodata = next((i for i, sec in enumerate(sections) if sec.name == ".rodata"), None)
        if rodata is not None:
            offsets = []
            for pos, (kind, sym, addend) in sorted(relocations[rodata].items()):
                idx = sym["st_shndx"]
                if (kind == 257 and isinstance(idx, int) and sections[idx].name in (".text", ".rodata.str1.1", ".rodata.str")
                        and locate(rodata, pos) is None):
                    offsets.append(pos)
            runs = []
            for pos in offsets:
                if not runs or pos != runs[-1][-1] + 8:
                    runs.append([])
                runs[-1].append(pos)
            for run in runs:
                if len(run) < 2 or any(data[rodata][run[0]:run[-1] + 8]):
                    continue
                entries = tuple(base_target(relocations[rodata][pos][1],
                                            relocations[rodata][pos][2]) for pos in run)
                for i, pos in enumerate(run):
                    tables[pos] = ("code_pointer_table", entries, i)

        # Preserve the bytes and relative offsets of anonymous constant blocks.
        blobs = []
        if rodata is not None:
            raw = data[rodata]
            occupied = [(start, end) for start, end, _, _ in ranges.get(rodata, [])]
            occupied += [(pos, pos + 8) for pos in relocations[rodata]]
            cursor = 0
            for start, end in sorted(occupied) + [(len(raw), len(raw))]:
                if cursor < start and any(raw[cursor:start]):
                    blob = raw[cursor:start]
                    blobs.append((cursor, start, hashlib.sha256(blob).hexdigest()))
                cursor = max(cursor, end)
        blob_starts = [start for start, _, _ in blobs]

        def target(sym, addend):
            idx, offset = sym["st_shndx"], sym["st_value"] + addend
            if idx == rodata and offset in tables:
                return tables[offset]
            if idx == rodata:
                i = bisect_right(blob_starts, offset) - 1
                if i >= 0:
                    start, end, digest = blobs[i]
                    if offset < end:
                        return "constant_block", digest, offset - start
            return base_target(sym, addend)

        result = defaultdict(Counter)
        for idx, start, size, name in functions:
            if size % 4 or start + size > len(data[idx]):
                raise ValueError("Invalid function size: " + name)
            words = []
            for pos in range(start, start + size, 4):
                word = int.from_bytes(data[idx][pos:pos + 4], "little")
                rel = relocations[idx].get(pos)
                if rel:
                    kind, sym, addend = rel
                    if kind in (282, 283):
                        word &= 0xfc000000
                    words.append((word, kind, target(sym, addend)))
                elif word & 0x7c000000 == 0x14000000:
                    immediate = word & 0x3ffffff
                    if immediate & 0x2000000:
                        immediate -= 0x4000000
                    found = locate(idx, pos + immediate * 4)
                    if found and found[2] == "STT_FUNC" and found[0] != name:
                        words.append((word & 0xfc000000, 283 if word & 0x80000000 else 282,
                                      ("symbol", found[0], found[1])))
                    else:
                        words.append(word)
                else:
                    words.append(word)

            result[name][tuple(words)] += 1
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--report-only", action="store_true")
    args = parser.parse_args()
    stock, candidate = inspect(args.stock), inspect(args.candidate)
    shared = stock.keys() & candidate.keys()
    same = {name for name in shared if stock[name] == candidate[name]}
    report = dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                  candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                  stock_names=len(stock), candidate_names=len(candidate),
                  stock_symbols=sum(sum(v.values()) for v in stock.values()),
                  candidate_symbols=sum(sum(v.values()) for v in candidate.values()),
                  matching_normalized_names=len(same), matching_names=sorted(same),
                  stock_only=sorted(stock.keys() - candidate.keys()),
                  candidate_only=sorted(candidate.keys() - stock.keys()),
                  different=sorted(shared - same), match=stock == candidate,
                  device_access=False,
                  normalization="Symbolic AArch64 references, direct branches and constant blocks. No source-line normalization.",
                  scope="Function bodies and referenced targets only. Data, ABI and hardware require separate checks.")
    print(json.dumps(report, indent=2))
    if not report["match"] and not args.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
