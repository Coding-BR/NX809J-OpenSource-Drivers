#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Conservatively classify AArch64 ELF function differences and relocations."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection

# ELF AArch64 relocation types and the instruction bits they replace.
MASKS = {
    273: 0x00ffffe0, 274: 0x60ffffe0, 275: 0x60ffffe0, 276: 0x60ffffe0,
    277: 0x003ffc00, 278: 0x003ffc00, 279: 0x0007ffe0, 280: 0x00ffffe0,
    282: 0x03ffffff, 283: 0x03ffffff, 284: 0x003ffc00, 285: 0x003ffc00,
    286: 0x003ffc00, 299: 0x003ffc00,
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def merge_constant_identity(data, entry_size, offset, relocation_offsets):
    """Identify one complete mergeable constant without trusting pointer bytes."""
    if entry_size <= 0 or len(data) % entry_size or not 0 <= offset < len(data):
        return None
    start = offset // entry_size * entry_size
    if any(start <= r < start + entry_size for r in relocation_offsets):
        return None
    return (data[start:start + entry_size].hex(), offset - start)



def readonly_cstring_identity(data, offset, relocations):
    """Identify bounded NUL-terminated ASCII content without relocated bytes."""
    if not 0 <= offset < len(data) or (offset and data[offset - 1] != 0):
        return None
    end = data.find(b"\0", offset, min(len(data), offset + 256))
    if end <= offset or any(c < 32 or c > 126 for c in data[offset:end]):
        return None
    # AArch64 relocations can cover up to eight bytes, including from before
    # the candidate string. Reject overlapping fields conservatively.
    if any(offset - 7 <= pos <= end for pos in relocations):
        return None
    return ("rodata_cstring", data[offset:end].hex())

def inspect(path, focus=(), merge_constants=False, rodata_cstrings=False, regions=()):
    with Path(path).open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian or elf["e_type"] != "ET_REL":
            raise ValueError("Expected little-endian AArch64 relocatable ELF")
        syms = list(elf.get_section_by_name(".symtab").iter_symbols())
        functions = defaultdict(list)
        objects = defaultdict(list)
        starts = defaultdict(lambda: defaultdict(set))
        for sym in syms:
            idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
            if not isinstance(idx, int) or not size or not sym.name:
                continue
            kind = sym["st_info"]["type"]
            if kind == "STT_FUNC":
                functions[sym.name].append((idx, start, size))
                starts[idx][start].add(sym.name)
            if kind == "STT_OBJECT":
                objects[idx].append((start, size, sym.name))
        for entries in objects.values():
            entries.sort(key=lambda item: (item[1], item[0], item[2]))

        section_relocations = defaultdict(set)
        if merge_constants or rodata_cstrings:
            for section in elf.iter_sections():
                if isinstance(section, RelocationSection):
                    section_relocations[section["sh_info"]].update(
                        rel["r_offset"] for rel in section.iter_relocations())

        region_map = {}
        region_relocations = defaultdict(list)
        for region in regions:
            section = elf.get_section_by_name(region["section"])
            start, size = region["offset"], region["size"]
            if (section is None or section.name != ".rodata" or not section["sh_flags"] & 2
                    or section["sh_flags"] & 5 or start < 0 or size <= 0
                    or start + size > section["sh_size"]):
                raise ValueError("Invalid read-only region")
            key = (elf.get_section_index(section.name), start)
            if key in region_map:
                raise ValueError("Duplicate read-only region")
            region_map[key] = size
        if region_map:
            for section in elf.iter_sections():
                if isinstance(section, RelocationSection) and section.is_RELA():
                    table = elf.get_section(section["sh_link"])
                    for rel in section.iter_relocations():
                        region_relocations[section["sh_info"]].append(
                            (rel["r_offset"], rel["r_info_type"],
                             table.get_symbol(rel["r_info_sym"]), rel["r_addend"]))

        def target_identity(sym, addend, allow_region=True):
            idx = sym["st_shndx"]
            if not isinstance(idx, int):
                return ("external", sym.name, addend) if sym.name else None
            offset = sym["st_value"] + addend
            section = elf.get_section(idx)
            if section.name == ".rodata.str1.1":
                data = section.data()
                end = data.find(b"\0", offset) if 0 <= offset < len(data) else -1
                return ("string", data[offset:end].hex()) if end >= offset >= 0 else None
            if (rodata_cstrings and section.name == ".rodata"
                    and section["sh_flags"] & 2 and not section["sh_flags"] & 5):
                identity = readonly_cstring_identity(section.data(), offset, section_relocations[idx])
                if identity is not None:
                    return identity
            if (merge_constants and section.name.startswith(".rodata.cst")
                    and section["sh_flags"] & 0x10 and not section["sh_flags"] & 1
                    and not section["sh_flags"] & 0x20):
                constant = merge_constant_identity(section.data(), section["sh_entsize"],
                                                   offset, section_relocations[idx])
                if constant is not None:
                    return ("constant", section.name, *constant)
            if allow_region and (idx, offset) in region_map:
                size = region_map[idx, offset]
                references = []
                for pos, typ, target, extra in region_relocations[idx]:
                    if not offset - 7 <= pos < offset + size:
                        continue
                    if typ != 257 or pos < offset or pos + 8 > offset + size:
                        return None
                    identity = target_identity(target, extra, False)
                    if identity is None:
                        return None
                    references.append((pos - offset, typ, identity))
                data = section.data()[offset:offset + size]
                return ("rodata_region", data.hex(), tuple(sorted(references)))
            names = starts[idx].get(offset)
            if names:
                return ("function", tuple(sorted(names)))
            for start, size, name in objects[idx]:
                if start <= offset < start + size:
                    return ("object", name, offset - start)
            # An anonymous section offset is not a stable identity across builds.
            return None

        relocs = {}
        for section in elf.iter_sections():
            if not isinstance(section, RelocationSection) or not section.is_RELA():
                continue
            idx = section["sh_info"]
            if not elf.get_section(idx)["sh_flags"] & 4:
                continue
            table = elf.get_section(section["sh_link"])
            for rel in section.iter_relocations():
                key = (idx, rel["r_offset"])
                if key in relocs:
                    raise ValueError("Multiple relocations at one instruction")
                relocs[key] = (rel["r_info_type"],
                               target_identity(table.get_symbol(rel["r_info_sym"]), rel["r_addend"]))

        result = defaultdict(list)
        for name, locations in functions.items():
            for idx, start, size in locations:
                section = elf.get_section(idx)
                code = section.data()[start:start + size]
                if len(code) != size or size % 4 or start % 4:
                    raise ValueError("Invalid function range: " + name)
                tokens, unknown, references = [], 0, 0
                for off, (word,) in zip(range(0, size, 4), struct.iter_unpack("<I", code)):
                    relocation = relocs.get((idx, start + off))
                    if relocation:
                        typ, target = relocation
                        references += 1
                        if typ not in MASKS or target is None:
                            unknown += 1
                            tokens.append(("unknown_relocation", typ, word))
                        else:
                            tokens.append(("relocation", typ, word & ~MASKS[typ], target))
                        continue
                    if word & 0x7c000000 == 0x14000000:
                        imm = word & 0x03ffffff
                        if imm & 0x02000000:
                            imm -= 0x04000000
                        dest = start + off + imm * 4
                        if start <= dest < start + size:
                            tokens.append(("branch", word & 0xfc000000, "within", dest - start))
                            continue
                        names = starts[idx].get(dest)
                        if names:
                            tokens.append(("branch", word & 0xfc000000, "function", tuple(sorted(names))))
                            continue
                    tokens.append(("word", word))
                shape, targets = [], []
                for index, token in enumerate(tokens):
                    if token[0] == "relocation":
                        shape.append(token[:3])
                        targets.append((index, token[1], token[3]))
                    elif token[0] == "branch" and token[2] == "function":
                        shape.append(token[:2])
                        targets.append((index, "branch", token[3]))
                    else:
                        shape.append(token)
                entry = {
                    "size": size, "raw": digest(code),
                    "normalized": digest(json.dumps(tokens, separators=(",", ":")).encode()),
                    "instruction_shape": digest(json.dumps(shape, separators=(",", ":")).encode()),
                    "targets": digest(json.dumps(targets, separators=(",", ":")).encode()),
                    "unknown_relocations": unknown, "relocations": references,
                }
                if name in focus:
                    entry["tokens"] = tokens
                result[name].append(entry)
        return result


def source_index(directory):
    result = defaultdict(set)
    if not directory:
        return result
    for path in sorted(Path(directory).glob("*.o")):
        if path.name in {"mac80211.o", "mac80211.mod.o"} or path.name.startswith("."):
            continue
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            table = elf.get_section_by_name(".symtab")
            if not table:
                continue
            for sym in table.iter_symbols():
                if (sym["st_info"]["type"] == "STT_FUNC" and
                        isinstance(sym["st_shndx"], int) and sym["st_size"]):
                    result[sym.name].add(path.stem + ".c")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--source-objects", type=Path, help="Candidate object directory for source leads")
    parser.add_argument("--focus", action="append", default=[], help="Include token differences for a named function")
    parser.add_argument("--merge-constants", action="store_true",
                        help="Compare complete fixed-size read-only mergeable constants without relocations")
    parser.add_argument("--rodata-cstrings", action="store_true",
                        help="Compare bounded unrelocated ASCII strings in read-only .rodata by content")
    parser.add_argument("--rodata-regions", type=Path,
                        help="Explicit reviewed read-only regions and sizes for each input")
    args = parser.parse_args()
    regions = json.loads(args.rodata_regions.read_text()) if args.rodata_regions else {}
    stock, candidate = (inspect(getattr(args, name), args.focus, args.merge_constants,
                                args.rodata_cstrings, regions.get(name, ()))
                        for name in ("stock", "candidate"))
    sources = source_index(args.source_objects)
    rows = []
    for name in sorted(stock.keys() | candidate.keys()):
        a, b = stock.get(name, []), candidate.get(name, [])
        row = {"name": name, "stock_sizes": sorted(x["size"] for x in a),
               "candidate_sizes": sorted(x["size"] for x in b),
               "source_leads": sorted(sources.get(name, []))}
        if not a or not b:
            status = "candidate_only" if not a else "stock_only"
        elif len(a) != 1 or len(b) != 1:
            status = "duplicate_name_review"
        else:
            x, y = a[0], b[0]
            row["unknown_relocations"] = [x["unknown_relocations"], y["unknown_relocations"]]
            if x["size"] != y["size"]:
                status = "size_changed"
            elif x["unknown_relocations"] or y["unknown_relocations"]:
                status = "unresolved_reference"
            elif x["normalized"] == y["normalized"]:
                status = "normalized_match"
                row["raw_bytes_equal"] = x["raw"] == y["raw"]
            elif x["instruction_shape"] == y["instruction_shape"]:
                status = "reference_changed"
            elif x["targets"] == y["targets"]:
                status = "instruction_changed"
            else:
                status = "instruction_and_reference_changed"
            if name in args.focus:
                row["first_token_differences"] = [
                    {"instruction_index": i, "stock": old, "candidate": new}
                    for i, (old, new) in enumerate(zip(x["tokens"], y["tokens"]))
                    if old != new
                ][:12]
        row["status"] = status
        rows.append(row)
    report = {
        "scope": "Static unique-name comparison. Only supported relocations with identifiable targets "
                 "are normalized. Duplicate names and anonymous targets require review. "
                 "A normalized match does not prove referenced data or runtime equivalence.",
        "stock_sha256": digest(args.stock.read_bytes()),
        "candidate_sha256": digest(args.candidate.read_bytes()),
        "counts": dict(sorted(Counter(row["status"] for row in rows).items())),
        "functions": rows,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
