#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare CoreSight TMC runtime content across ELF section ordering changes."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from compare_all_function_symbols import inspect as function_symbols
from compare_module_runtime import (compare_codetag_lines, compare_contents,
                                    compare_named_objects, inspect as relocations)


def elf_details(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64" and elf.little_endian
        symbols = elf.get_section_by_name(".symtab")
        text_idx = elf.get_section_index(".text")
        text = elf.get_section(text_idx).data()
        functions = [(s["st_value"], s["st_size"], s.name, s["st_shndx"])
                     for s in symbols.iter_symbols()
                     if s["st_info"]["type"] == "STT_FUNC" and s["st_size"]
                     and isinstance(s["st_shndx"], int)]

        def target(symbol, addend):
            idx, offset = symbol["st_shndx"], symbol["st_value"] + addend
            if not isinstance(idx, int):
                return symbol.name, addend
            hits = [(size, name, offset - start) for start, size, name, section in functions
                    if section == idx and start <= offset < start + size]
            if hits:
                _, name, delta = min(hits)
                return name, delta
            return elf.get_section(idx).name, offset

        def section_relocs(idx):
            result = {}
            for section in elf.iter_sections():
                if section["sh_type"] != "SHT_RELA" or section["sh_info"] != idx:
                    continue
                table = elf.get_section(section["sh_link"])
                for rel in section.iter_relocations():
                    offset = rel["r_offset"]
                    assert offset not in result
                    result[offset] = (rel["r_info_type"], table.get_symbol(rel["r_info_sym"]),
                                      rel["r_addend"])
            return result

        # Compare every function body separately. Account for all remaining executable
        # words as alternative instructions, KCFI prefixes or alignment padding.
        covered = bytearray(len(text))
        for start, size, _, idx in functions:
            if idx == text_idx:
                assert 0 <= start <= start + size <= len(text)
                covered[start:start + size] = b"\1" * size
        alt = elf.get_section_by_name(".altinstructions").data()
        alt_rels = section_relocs(elf.get_section_index(".altinstructions"))
        assert len(alt) % 12 == 0 and len(alt_rels) == 2 * (len(alt) // 12)
        text_rels = section_relocs(text_idx)
        for offset in range(4, len(alt), 12):
            _, symbol, addend = alt_rels[offset]
            length = alt[offset + 7]
            if length:
                assert symbol["st_shndx"] == text_idx
                start = symbol["st_value"] + addend
                assert 0 <= start < start + length <= len(text)
                assert not any(start <= rel < start + length for rel in text_rels)
                covered[start:start + length] = b"\1" * length
        prefixes = Counter()
        starts = {start: name for start, _, name, idx in functions if idx == text_idx}
        assert len(text) % 4 == 0
        for offset in range(0, len(text), 4):
            if any(covered[offset:offset + 4]):
                assert all(covered[offset:offset + 4])
                continue
            word = text[offset:offset + 4]
            if word in (bytes(4), bytes.fromhex("1f2003d5")):
                continue
            assert offset + 4 in starts, ("unaccounted executable word", offset, word.hex())
            prefixes[(starts[offset + 4], word.hex())] += 1

        def records(name):
            section = elf.get_section_by_name(name)
            data = section.data()
            rels = section_relocs(elf.get_section_index(name))
            result = Counter()
            bounds = []
            cie_for_record = {}
            if name == ".altinstructions":
                bounds = [(i, i + 12, False) for i in range(0, len(data), 12)]
            else:
                cursor, cies = 0, {}
                while cursor < len(data):
                    size = int.from_bytes(data[cursor:cursor + 4], "little")
                    if not size:
                        assert not any(data[cursor:])
                        break
                    assert size >= 4 and cursor + 4 + size <= len(data)
                    is_cie = data[cursor + 4:cursor + 8] == bytes(4)
                    if is_cie:
                        cies[cursor] = data[cursor:cursor + 4 + size]
                    else:
                        ref = int.from_bytes(data[cursor + 4:cursor + 8], "little")
                        assert cursor + 4 - ref in cies
                        cie_for_record[cursor] = cies[cursor + 4 - ref]
                    bounds.append((cursor, cursor + 4 + size, not is_cie))
                    cursor += 4 + size
                assert cies
            seen = set()
            for start, end, fde in bounds:
                raw = bytearray(data[start:end])
                if fde:
                    raw[4:8] = bytes(4)
                entries = []
                for offset, (kind, symbol, addend) in rels.items():
                    if not start <= offset < end:
                        continue
                    relative = offset - start
                    assert kind == 261 and relative + 4 <= len(raw)
                    value = target(symbol, addend)
                    if name == ".altinstructions" and relative == 4 and raw[11]:
                        assert symbol["st_shndx"] == text_idx
                        addr = symbol["st_value"] + addend
                        replacement = text[addr:addr + raw[11]]
                        assert len(replacement) == raw[11]
                        value = ("replacement", replacement.hex())
                    raw[relative:relative + 4] = bytes(4)
                    entries.append((relative, kind, value))
                    seen.add(offset)
                result[(bytes(raw), tuple(sorted(entries)), cie_for_record.get(start))] += 1
            assert seen == set(rels)
            return result

        strings = elf.get_section_by_name(".rodata.str1.1").data()
        return {"prefixes": prefixes, "alternatives": records(".altinstructions"),
                "unwind": records(".init.eh_frame"),
                "strings": Counter(s for s in strings.split(b"\0") if s)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    a, b = args.stock, args.candidate
    fa, fb = function_symbols(a), function_symbols(b)
    da, db = elf_details(a), elf_details(b)
    ra, rb = relocations(a), relocations(b)
    sections = {k: ra[k] == rb[k] for k in ra
                if k not in (".rela.altinstructions", ".rela.init.eh_frame")}
    contents = compare_contents(a, b)
    special = {".text", ".rodata", ".rodata.str1.1", ".bss", ".init.eh_frame",
               ".altinstructions", ".codetag.alloc_tags"}
    for name in special:
        contents.pop(name, None)
    named = {name: compare_named_objects(a, b, name)["match"]
             for name in (".rodata", ".data", ".bss")}
    checks = {"function_bytes": fa == fb, **{k: da[k] == db[k] for k in da},
              "relocations": all(sections.values()), "other_sections": all(contents.values()),
              "named_objects": all(named.values()),
              "allocation_tags": compare_codetag_lines(a, b)["match"]}
    print(json.dumps({"match": all(checks.values()), "checks": checks,
                      "function_count": sum(fa.values()), "relocation_sections": sections,
                      "other_sections": contents, "named_objects": named,
                      "stock_sha256": hashlib.sha256(a.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(b.read_bytes()).hexdigest()}, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
