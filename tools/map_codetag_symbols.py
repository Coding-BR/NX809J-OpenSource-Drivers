#!/usr/bin/env python3
"""Propose ARM64 allocation tag aliases by function and section order.

The result requires review and must pass the separate section and relocation
comparison. Source line differences are reported by compare_module_runtime.
"""
import argparse
from collections import defaultdict
import json
import re
from elftools.elf.elffile import ELFFile


def inspect(path):
    with open(path, "rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian ARM64")
        section = elf.get_section_by_name(".codetag.alloc_tags")
        index = elf.get_section_index(".codetag.alloc_tags")
        symbols = elf.get_section_by_name(".symtab")
        tags = defaultdict(list)
        if not section:
            return tags
        for sym in symbols.iter_symbols():
            if sym["st_shndx"] != index or sym["st_info"]["type"] != "STT_OBJECT":
                continue
            match = re.fullmatch(r"(.+\._alloc_tag)(?:\.\d+)?", sym.name)
            if not match or sym["st_size"] != 40:
                raise ValueError("Unexpected tag symbol " + sym.name)
            tags[match.group(1)].append([sym["st_value"], sym.name, None])
        relocations = elf.get_section_by_name(".rela.codetag.alloc_tags")
        if relocations:
            table = elf.get_section(relocations["sh_link"])
            counters = {}
            for rel in relocations.iter_relocations():
                offset = rel["r_offset"]
                target = table.get_symbol(rel["r_info_sym"])
                if target.name and "_alloc_tag_cntr" in target.name:
                    counters[offset] = target.name
            for group in tags.values():
                for tag in group:
                    tag[2] = counters.get(tag[0] + 32)
        for group in tags.values():
            group.sort()
        return tags


def generated_objects(path):
    """Collect compiler-generated counters and once-only flags by name stem."""
    with open(path, "rb") as stream:
        elf = ELFFile(stream)
        groups = defaultdict(list)
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            if not isinstance(sym["st_shndx"], int) or sym["st_info"]["type"] != "STT_OBJECT":
                continue
            match = re.fullmatch(r"(.+\.(?:_alloc_tag_cntr|__already_done|__key|__msg|_rs)|\.compoundliteral)(?:\.\d+)?", sym.name)
            if match:
                section = elf.get_section(sym["st_shndx"])
                start, size = sym["st_value"], sym["st_size"]
                content = section.data()[start:start + size] if match.group(1).endswith(".__msg") else None
                groups[match.group(1)].append((section.name, start, size, sym.name, content))
        return {key: sorted(values) for key, values in groups.items()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True)
    p.add_argument("--candidate", required=True)
    args = p.parse_args()
    stock, candidate = inspect(args.stock), inspect(args.candidate)
    if stock.keys() != candidate.keys():
        raise ValueError("Different allocation-tag functions")
    aliases = {}
    for key in sorted(stock):
        if len(stock[key]) != len(candidate[key]):
            raise ValueError("Different tag count for " + key)
        for old, new in zip(stock[key], candidate[key]):
            for i in (1, 2):
                if bool(old[i]) != bool(new[i]):
                    raise ValueError("Different counter presence for " + key)
                if old[i] and old[i] != new[i]:
                    aliases[new[i]] = old[i]
    old_objects, new_objects = generated_objects(args.stock), generated_objects(args.candidate)
    for key in sorted(old_objects.keys() & new_objects.keys()):
        old, new = old_objects[key], new_objects[key]
        if len(old) != len(new):
            raise ValueError("Different generated object count for " + key)
        for a, b in zip(old, new):
            if a[0] != b[0] or a[2] != b[2] or a[4] != b[4]:
                raise ValueError("Different generated object layout for " + key)
            if a[3] != b[3]:
                aliases[b[3]] = a[3]
    if len(set(aliases.values())) != len(aliases):
        raise ValueError("Nonunique aliases")
    print(json.dumps(aliases, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
