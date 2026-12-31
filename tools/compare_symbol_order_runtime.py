#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare runtime sections while accounting for independently ordered functions."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from compare_module_runtime import (CONTENT_SECTIONS, compare_codetag_lines,
                                    compare_named_objects, inspect)

CODE = (".text", ".init.text", ".exit.text")


def code_objects(elf, name):
    section = elf.get_section_by_name(name)
    if section is None:
        return None
    index = elf.get_section_index(name)
    data = section.data()
    symbols = [s for s in elf.get_section_by_name(".symtab").iter_symbols()
               if s["st_shndx"] == index and s["st_info"]["type"] == "STT_FUNC" and s["st_size"]]
    reloc_section = elf.get_section_by_name(".rela" + name)
    relocated = {r["r_offset"] for r in reloc_section.iter_relocations()} if reloc_section else set()
    covered = bytearray(len(data))
    objects = []
    for sym in symbols:
        start, size = sym["st_value"], sym["st_size"]
        if start + size > len(data):
            raise ValueError("Function outside " + name)
        covered[start:start + size] = b"\1" * size
    for sym in symbols:
        start, size = sym["st_value"], sym["st_size"]
        # KCFI places a type word immediately before address-taken functions.
        prefix = data[start - 4:start] if start >= 4 and not any(covered[start - 4:start]) else b""
        if prefix:
            covered[start - 4:start] = b"\1" * 4
        branches = []
        for offset in range(0, size, 4):
            address = start + offset
            word = struct.unpack_from("<I", data, address)[0]
            if word & 0x7c000000 != 0x14000000 or address in relocated:
                continue
            immediate = word & 0x03ffffff
            if immediate & 0x02000000:
                immediate -= 0x04000000
            target = address + immediate * 4
            if start <= target < start + size:
                destination = (("self", target - start),)
            else:
                destination = tuple(sorted((s.name, target - s["st_value"]) for s in symbols
                                           if s["st_value"] <= target < s["st_value"] + s["st_size"]))
                if not destination:
                    raise ValueError("Unresolved direct branch in " + sym.name)
            branches.append((offset, destination))
        objects.append((sym.name, data[start:start + size], prefix, tuple(branches)))
    gaps = bytes(b for b, used in zip(data, covered) if not used)
    return sorted(objects), gaps


def frame_records(elf):
    section = elf.get_section_by_name(".init.eh_frame")
    if section is None:
        return None
    data = section.data()
    rel = elf.get_section_by_name(".rela.init.eh_frame")
    symbols = list(elf.get_section_by_name(".symtab").iter_symbols())
    functions = [(s["st_shndx"], s["st_value"], s["st_size"], s.name)
                 for s in symbols if s["st_info"]["type"] == "STT_FUNC"
                 and isinstance(s["st_shndx"], int) and s["st_size"]]
    entries = []
    if rel:
        table = elf.get_section(rel["sh_link"])
        for item in rel.iter_relocations():
            sym = table.get_symbol(item["r_info_sym"])
            index, offset = sym["st_shndx"], sym["st_value"] + item["r_addend"]
            names = sorted((name, offset - start) for idx, start, size, name in functions
                           if idx == index and start <= offset < start + size)
            if not names:
                raise ValueError("Unresolved frame relocation target")
            entries.append((item["r_offset"], item["r_info_type"], tuple(names)))
    return canonical_frame_records(data, entries)


def canonical_frame_records(data, entries):
    """Resolve .eh_frame CIE back-pointers before comparing reordered FDEs."""
    parsed, cies, pos, used = [], {}, 0, 0
    while pos < len(data):
        if len(data) - pos < 4:
            raise ValueError("Truncated frame length")
        length = struct.unpack_from("<I", data, pos)[0]
        if length == 0:
            if any(data[pos:]):
                raise ValueError("Unexpected frame terminator")
            break
        if length < 4 or length == 0xffffffff or pos + 4 + length > len(data):
            raise ValueError("Invalid frame length")
        end = pos + 4 + length
        related = tuple(sorted((off - pos, typ, target) for off, typ, target in entries
                               if pos <= off < end))
        used += len(related)
        raw = data[pos:end]
        pointer = struct.unpack_from("<I", raw, 4)[0]
        if pointer == 0:
            cies[pos] = (raw, related)
            parsed.append((raw, related, ()))
        else:
            cie_pos = pos + 4 - pointer
            if cie_pos not in cies:
                raise ValueError("Invalid frame CIE pointer")
            parsed.append((raw[:4] + bytes(4) + raw[8:], related, cies[cie_pos]))
        pos = end
    if used != len(entries):
        raise ValueError("Frame relocation outside a record")
    return sorted(parsed)


def identical_data_layout(first, second, name):
    """Accept unnamed data only when every byte and named object position agrees."""
    def layout(elf):
        index = elf.get_section_index(name)
        section = elf.get_section_by_name(name)
        symbols = sorted((s.name, s["st_value"], s["st_size"])
                         for s in elf.get_section_by_name(".symtab").iter_symbols()
                         if s["st_shndx"] == index and s["st_info"]["type"] == "STT_OBJECT")
        return section.data(), symbols
    return layout(first) == layout(second)


def compare(stock, candidate, anonymous_rodata=None):
    a_reloc, b_reloc = inspect(stock), inspect(candidate, anonymous_rodata=anonymous_rodata)
    reloc = {k: a_reloc[k] == b_reloc[k] for k in a_reloc if k != ".rela.init.eh_frame"}
    contents = {}
    with open(stock, "rb") as a, open(candidate, "rb") as b:
        x, y = ELFFile(a), ELFFile(b)
        if x["e_machine"] != "EM_AARCH64" or y["e_machine"] != "EM_AARCH64":
            raise ValueError("Expected AArch64")
        for name in CONTENT_SECTIONS:
            s, t = x.get_section_by_name(name), y.get_section_by_name(name)
            if s is None and t is None:
                continue
            if s is None or t is None:
                contents[name] = False
            elif name in CODE:
                contents[name] = code_objects(x, name) == code_objects(y, name)
            elif name == ".init.eh_frame":
                contents[name] = frame_records(x) == frame_records(y)
            elif name == ".rodata.str1.1":
                contents[name] = Counter(s.data().split(b"\0")) == Counter(t.data().split(b"\0"))
            elif name in (".data", ".rodata", ".bss"):
                contents[name] = identical_data_layout(x, y, name) or compare_named_objects(
                    stock, candidate, name, aliases={}, anonymous_rodata=anonymous_rodata)["match"]
            elif name == ".codetag.alloc_tags":
                contents[name] = compare_codetag_lines(stock, candidate)["match"]
            else:
                contents[name] = s.data() == t.data()
    return {"match": all(contents.values()) and all(reloc.values()),
            "stock_sha256": hashlib.sha256(Path(stock).read_bytes()).hexdigest(),
            "candidate_sha256": hashlib.sha256(Path(candidate).read_bytes()).hexdigest(),
            "anonymous_rodata_map": anonymous_rodata,
            "content_sections": contents, "relocation_sections": reloc,
            "scope": "Named function bytes and preceding type words, remaining bytes, named data, "
                     "string multisets, frame records with resolved targets, and runtime relocations."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--anonymous-rodata-map", type=Path)
    parser.add_argument("--require-match", action="store_true")
    args = parser.parse_args()
    mapping = json.loads(args.anonymous_rodata_map.read_text()) if args.anonymous_rodata_map else None
    result = compare(args.stock, args.candidate, mapping)
    print(json.dumps(result, indent=2, sort_keys=True))
    if args.require_match and not result["match"]:
        raise SystemExit(1)
