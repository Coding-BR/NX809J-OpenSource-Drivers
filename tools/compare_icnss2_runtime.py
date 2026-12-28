#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ICNSS2 ELF content after resolving section ordering and local references."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from compare_all_function_symbols import inspect as functions
from compare_coresight_tmc_runtime import elf_details
from compare_module_runtime import compare_codetag_lines, compare_contents, inspect as generic_relocs


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Image:
    def __init__(self, path):
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            assert elf["e_machine"] == "EM_AARCH64" and elf.little_endian
            self.sections = {i: (s.name, s["sh_size"], s["sh_flags"],
                                 bytes(s.data()) if s["sh_type"] != "SHT_NOBITS" and s["sh_flags"] & 2 else b"")
                             for i, s in enumerate(elf.iter_sections())}
            self.indices = {v[0]: i for i, v in self.sections.items()}
            symtab = elf.get_section_by_name(".symtab")
            self.symbols = [(s.name, s["st_shndx"], s["st_value"], s["st_size"], s["st_info"]["type"])
                            for s in symtab.iter_symbols()]
            self.rels = defaultdict(dict)
            for sec in elf.iter_sections():
                if sec["sh_type"] != "SHT_RELA":
                    continue
                idx = sec["sh_info"]
                if not self.sections[idx][2] & 2:
                    continue
                tab = elf.get_section(sec["sh_link"])
                for r in sec.iter_relocations():
                    s = tab.get_symbol(r["r_info_sym"])
                    pos = r["r_offset"]
                    assert pos not in self.rels[idx]
                    self.rels[idx][pos] = (r["r_info_type"], s.name, s["st_shndx"],
                                           s["st_value"] + r["r_addend"])
        self.ranges = defaultdict(list)
        for name, idx, start, size, kind in self.symbols:
            if (isinstance(idx, int) and size and kind in ("STT_FUNC", "STT_OBJECT")
                    and self.sections[idx][2] & 2):
                self.ranges[idx].append((start, start + size, ("symbol", name, size)))
        for idx, ranges in self.ranges.items():
            ranges.sort()
            for a, b in zip(ranges, ranges[1:]):
                assert a[1] <= b[0], (self.sections[idx][0], a, b)
        # Anonymous read-only data includes a contiguous pointer table and two
        # compiler-emitted constant blocks. Discover them from symbol boundaries
        # and relocation runs, avoiding build-specific absolute offsets.
        idx = self.indices[".rodata"]
        data = self.sections[idx][3]
        known = list(self.ranges[idx])
        cursor = 0
        gaps = []
        for start, end, _ in known + [(len(data), len(data), ())]:
            if cursor < start:
                gaps.append((cursor, start))
            cursor = end
        for start, end in gaps:
            offsets = sorted(p for p in self.rels[idx] if start <= p < end)
            runs = []
            for p in offsets:
                assert self.rels[idx][p][0] == 257 and p + 8 <= end
                if not runs or p != runs[-1][-1] + 8:
                    runs.append([])
                runs[-1].append(p)
            cursor = start
            for run in runs + [[]]:
                stop = run[0] if run else end
                if cursor < stop and any(data[cursor:stop]):
                    self.ranges[idx].append((cursor, stop, ("blob", digest(data[cursor:stop]))))
                if run:
                    stop = run[-1] + 8
                    assert not any(data[run[0]:stop])
                    self.ranges[idx].append((run[0], stop, ("table", "")))
                    cursor = stop
        for idx in self.ranges:
            self.ranges[idx].sort()
        self.starts = {idx: [r[0] for r in ranges] for idx, ranges in self.ranges.items()}
        self.identities = {}
        # Resolve duplicate static object names by their contents and references.
        for idx, ranges in self.ranges.items():
            secname, _, _, data = self.sections[idx]
            for start, end, label in ranges:
                if label[0] not in ("symbol", "table"):
                    continue
                raw = data[start:end] if data else b""
                refs = [(p - start, typ, self.base_target(name, dest, off))
                        for p, (typ, name, dest, off) in self.rels[idx].items()
                        if start <= p < end]
                signature = digest(repr((digest(raw), sorted(refs))).encode())
                self.identities[(idx, start)] = (label, signature)
        # Fingerprints are needed for duplicate names and anonymous tables.
        counts = Counter(label for ranges in self.ranges.values() for _, _, label in ranges)
        self.duplicates = {label for label, n in counts.items() if n > 1} | {("table", "")}

    def locate(self, idx, offset):
        ranges = self.ranges.get(idx, [])
        n = bisect_right(self.starts.get(idx, []), offset) - 1
        if n >= 0:
            start, end, label = ranges[n]
            if offset < end:
                return start, label
        return None

    def base_target(self, name, idx, offset):
        if not isinstance(idx, int):
            return ("external", name, offset)
        sec, size, _, data = self.sections[idx]
        if sec in (".rodata.str1.1", ".rodata.str", "__ksymtab_strings"):
            assert 0 <= offset < size
            end = data.find(b"\0", offset)
            assert end >= offset
            return ("string", data[offset:end].hex())
        found = self.locate(idx, offset) if hasattr(self, "starts") else None
        if found:
            start, label = found
            return (sec, label, offset - start)
        return (sec, "offset", offset)

    def target(self, name, idx, offset):
        base = self.base_target(name, idx, offset)
        if not isinstance(idx, int):
            return base
        found = self.locate(idx, offset)
        if found and found[1] in self.duplicates:
            start, label = found
            _, sig = self.identities[(idx, start)]
            return (self.sections[idx][0], label, sig, offset - start)
        return base

    def references(self, section):
        idx = self.indices[section]
        result = []
        for pos, (typ, name, dest, off) in self.rels[idx].items():
            found = self.locate(idx, pos)
            assert found, ("unowned relocation", section, hex(pos))
            start, label = found
            if label in self.duplicates:
                label = self.identities[(idx, start)]
            result.append((label, pos - start, typ, self.target(name, dest, off)))
        return Counter(result)

    def objects(self, section):
        idx = self.indices[section]
        data = self.sections[idx][3]
        cursor = 0
        for start, end, _ in self.ranges[idx]:
            assert not any(data[cursor:start]), ("unaccounted data", section, cursor, start)
            cursor = end
        assert not any(data[cursor:]), ("unaccounted data", section, cursor)
        return Counter(self.identities[(idx, start)] if (idx, start) in self.identities
                       else (label, None)
                       for start, _, label in self.ranges[idx])

    def records(self, section, width):
        idx = self.indices[section]
        data = self.sections[idx][3]
        assert len(data) % width == 0
        records = Counter()
        seen = set()
        for start in range(0, len(data), width):
            raw = bytearray(data[start:start + width])
            if section == "__bug_table":
                # CONFIG_DEBUG_BUGVERBOSE stores the source line at byte 8.
                # Report it separately, while preserving the flags at byte 10.
                assert width == 12
                raw[8:10] = bytes(2)
            refs = []
            for pos, (typ, name, dest, off) in self.rels[idx].items():
                if start <= pos < start + width:
                    relative = pos - start
                    size = {260: 8, 261: 4}[typ]
                    assert relative + size <= width
                    raw[relative:relative + size] = bytes(size)
                    refs.append((relative, typ, self.target(name, dest, off)))
                    seen.add(pos)
            records[(bytes(raw), tuple(sorted(refs)))] += 1
        assert seen == set(self.rels[idx])
        return records

    def bug_lines(self):
        idx = self.indices["__bug_table"]
        data = self.sections[idx][3]
        result = {}
        for start in range(0, len(data), 12):
            refs = []
            for pos in (start, start + 4):
                typ, name, dest, off = self.rels[idx][pos]
                assert typ == 261
                refs.append(self.target(name, dest, off))
            key = tuple(refs) + (int.from_bytes(data[start + 10:start + 12], "little"),)
            assert key not in result
            result[key] = int.from_bytes(data[start + 8:start + 10], "little")
        return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    a, b = Image(args.stock), Image(args.candidate)
    da, db = elf_details(args.stock), elf_details(args.candidate)
    checks = {"function_bytes": functions(args.stock) == functions(args.candidate),
              **{k: da[k] == db[k] for k in da}}
    for section in (".rodata", ".data", ".bss", ".data..percpu"):
        checks["objects:" + section] = a.objects(section) == b.objects(section)
    for section in (".text", ".rodata", ".data"):
        x, y = a.references(section), b.references(section)
        checks["references:" + section] = x == y
    for section, width in (("__bug_table", 12), ("__ksymtab", 12), ("__jump_table", 16)):
        checks["records:" + section] = a.records(section, width) == b.records(section, width)
    ra, rb = generic_relocs(args.stock), generic_relocs(args.candidate)
    for section in ra:
        if section not in (".rela.text", ".rela.rodata", ".rela.altinstructions", ".rela.init.eh_frame"):
            checks["relocations:" + section] = ra[section] == rb[section]
    contents = compare_contents(args.stock, args.candidate)
    for section, match in contents.items():
        if section not in (".text", ".rodata", ".rodata.str1.1", ".data", ".bss",
                           ".init.eh_frame", ".altinstructions", ".codetag.alloc_tags"):
            checks["section:" + section] = match
    tags = compare_codetag_lines(args.stock, args.candidate)
    checks["allocation_tags"] = tags["match"]
    # All other allocated sections must match byte for byte. Version tables are
    # compared by symbol and CRC in the build script. Build IDs and modinfo
    # contain build metadata, including the stock-only built_with tag.
    normalized = {".text", ".rodata", ".rodata.str1.1", ".data", ".bss",
                  ".data..percpu", ".init.eh_frame", ".altinstructions",
                  ".codetag.alloc_tags", "__bug_table", "__ksymtab", "__jump_table",
                  "__versions", "__version_ext_names", "__version_ext_crcs",
                  ".modinfo", ".note.gnu.build-id"}
    allocated = lambda image: {name: (size, flags, data) for name, size, flags, data
                               in image.sections.values() if flags & 2}
    aa, bb = allocated(a), allocated(b)
    checks["allocated_section_names"] = aa.keys() == bb.keys()
    for name in sorted(aa.keys() & bb.keys() - normalized):
        checks["allocated:" + name] = aa[name] == bb[name]
    la, lb = a.bug_lines(), b.bug_lines()
    checks["bug_line_locations"] = la.keys() == lb.keys()
    line_differences = [{"location": repr(k[0]), "stock": la[k], "candidate": lb[k]}
                        for k in sorted(la.keys() & lb.keys(), key=repr) if la[k] != lb[k]]
    print(json.dumps({"match": all(checks.values()), "checks": checks,
                      "bug_line_differences": line_differences,
                      "allocation_tag_line_differences": tags.get("line_differences", []),
                      "stock_sha256": digest(args.stock.read_bytes()),
                      "candidate_sha256": digest(args.candidate.read_bytes())}, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
