#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare MHI runtime sections with ARM64 jump and alternative records reordered."""
from collections import Counter, defaultdict
from elftools.elf.elffile import ELFFile
from compare_module_runtime import inspect
from compare_symbol_order_runtime import compare


def jump_records(path):
    with open(path, "rb") as stream:
        elf = ELFFile(stream)
        section = elf.get_section_by_name("__jump_table")
        if not section or section["sh_size"] % 16:
            raise ValueError("Unexpected ARM64 jump table layout")
        groups = defaultdict(list)
        for source, kind, target in inspect(path)[".rela__jump_table"]:
            prefix = "__jump_table+"
            if not source.startswith(prefix):
                raise ValueError("Unexpected jump table relocation source")
            offset = int(source[len(prefix):], 16)
            if offset % 16 not in (0, 4, 8) or offset >= section["sh_size"]:
                raise ValueError("Unexpected jump table relocation offset")
            groups[offset // 16].append((offset % 16, kind, target))
        if len(groups) != section["sh_size"] // 16 or any(
                sorted(x[0] for x in group) != [0, 4, 8] for group in groups.values()):
            raise ValueError("Incomplete jump table records")
        return Counter(tuple(sorted(group)) for group in groups.values())


def alternative_records(path):
    with open(path, "rb") as stream:
        elf = ELFFile(stream)
        section = elf.get_section_by_name(".altinstructions")
        reloc = elf.get_section_by_name(".rela.altinstructions")
        if not section or not reloc or section["sh_size"] % 12:
            raise ValueError("Unexpected ARM64 alternatives layout")
        data = section.data()
        table = elf.get_section(reloc["sh_link"])
        symbols = list(elf.get_section_by_name(".symtab").iter_symbols())
        functions = [(s["st_shndx"], s["st_value"], s["st_size"], s.name) for s in symbols
                     if s["st_info"]["type"] == "STT_FUNC" and s["st_size"]]
        groups = defaultdict(list)
        for item in reloc.iter_relocations():
            position = item["r_offset"]
            field = position % 12
            if field not in (0, 4) or position >= len(data):
                raise ValueError("Unexpected alternative relocation offset")
            sym = table.get_symbol(item["r_info_sym"])
            index = sym["st_shndx"]
            offset = sym["st_value"] + item["r_addend"]
            if not isinstance(index, int):
                target = ("symbol", sym.name, item["r_addend"])
            else:
                names = sorted((name, offset - start) for idx, start, size, name in functions
                               if idx == index and start <= offset < start + size)
                if names:
                    target = ("function", tuple(names))
                else:
                    # Inline alternative instructions can lie outside named functions.
                    length = data[position - field + (10 if field == 0 else 11)]
                    body = elf.get_section(index)
                    if offset < 0 or offset + length > body["sh_size"] or not length:
                        raise ValueError("Invalid inline alternative range")
                    target = ("inline", body.name, body.data()[offset:offset + length].hex())
            groups[position // 12].append((field, item["r_info_type"], target))
        if len(groups) != len(data) // 12 or any(
                sorted(x[0] for x in group) != [0, 4] for group in groups.values()):
            raise ValueError("Incomplete alternative records")
        return Counter((data[i*12+8:i*12+12].hex(), tuple(sorted(group)))
                       for i, group in groups.items())


def compare_mhi(stock, candidate):
    result = compare(stock, candidate)
    jump = jump_records(stock), jump_records(candidate)
    alt = alternative_records(stock), alternative_records(candidate)
    result["original_comparator_match"] = result["match"]
    result["record_comparisons"] = {
        "jump_table": {"match": jump[0] == jump[1], "count": sum(jump[0].values())},
        "alternatives": {"match": alt[0] == alt[1], "count": sum(alt[0].values())},
    }
    result["relocation_sections"][".rela__jump_table"] = jump[0] == jump[1]
    result["relocation_sections"][".rela.altinstructions"] = alt[0] == alt[1]
    result["match"] = all(result["content_sections"].values()) and all(result["relocation_sections"].values())
    result["scope"] = ("Named function bytes, data and runtime relocations. ARM64 jump and alternative "
                       "records are compared as multisets with their fields and targets preserved.")
    return result
