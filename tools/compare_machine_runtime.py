#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare machine_dlkm runtime with explicitly recorded build-path differences."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
from elftools.elf.elffile import ELFFile
from compare_module_runtime import inspect
from compare_symbol_order_runtime import compare
from compare_module_runtime import compare_codetag_lines

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "references/nx809j-machine-dlkm-source-abi/anonymous-rodata-map.json"
# Only the two observed build paths are mapped. Other strings remain distinct.
PATHS = {
    "nx809j-machine/asoc/audio_machine.c": "../vendor/qcom/opensource/audio-kernel/asoc/audio_machine.c",
    "nx809j-machine/asoc/msm_common.c": "../vendor/qcom/opensource/audio-kernel/asoc/msm_common.c",
}


def canonical_bytes(value):
    """Map only the two recorded compiler paths, preserving all other bytes."""
    return next((v.encode() for k, v in PATHS.items() if k.encode() == value), value)


def jump_records(path, relocations):
    """Compare complete 16-byte jump records independent of their order."""
    with open(path, "rb") as stream:
        elf = ELFFile(stream)
        section = elf.get_section_by_name("__jump_table")
        if not section or section["sh_size"] % 16:
            raise ValueError("Unexpected jump table layout")
        index = elf.get_section_index("__jump_table")
        for rel in elf.iter_sections():
            if rel["sh_type"] != "SHT_RELA":
                continue
            symbols = elf.get_section(rel["sh_link"])
            for entry in rel.iter_relocations():
                if symbols.get_symbol(entry["r_info_sym"])["st_shndx"] == index:
                    raise ValueError("Jump table has incoming relocations")
        data = section.data()
    records = [[] for _ in range(len(data) // 16)]
    for location, kind, target in relocations:
        match = re.fullmatch(r"__jump_table\+([0-9a-f]+)", location)
        if not match:
            raise ValueError("Unexpected jump relocation location")
        offset = int(match.group(1), 16)
        if offset >= len(data):
            raise ValueError("Jump relocation outside section")
        records[offset // 16].append((offset % 16, kind, target))
    return sorted((data[i * 16:(i + 1) * 16].hex(), tuple(sorted(record)))
                  for i, record in enumerate(records))


def compare_machine(stock, candidate):
    mapping = json.loads(MAP.read_text())
    base = compare(stock, candidate, mapping)
    old, new = inspect(stock), inspect(candidate, anonymous_rodata=mapping)

    def strings(path):
        with open(path, "rb") as stream:
            section = ELFFile(stream).get_section_by_name(".rodata.str1.1")
            return section.data().split(bytes([0]))

    def path_targets(entries):
        result = []
        for location, kind, target in entries:
            if target.startswith("string:"):
                raw = bytes.fromhex(target[7:])
                # Preserve arbitrary non-UTF8 data without interpreting it.
                replacement = canonical_bytes(raw)
                target = "string:" + replacement.hex()
            result.append((location, kind, target))
        return sorted(result)

    # Compare byte strings as multisets, including empty padding entries.
    def normalized_strings(path):
        return Counter(canonical_bytes(item) for item in strings(path))

    contents = dict(base["content_sections"])
    contents[".rodata.str1.1"] = normalized_strings(stock) == normalized_strings(candidate)
    reloc = dict(base["relocation_sections"])
    reloc[".rela.codetag.alloc_tags"] = path_targets(old[".rela.codetag.alloc_tags"]) == path_targets(new[".rela.codetag.alloc_tags"])
    reloc[".rela__jump_table"] = jump_records(stock, old[".rela__jump_table"]) == jump_records(candidate, new[".rela__jump_table"])
    tags = compare_codetag_lines(stock, candidate)
    return {
        "stock_sha256": base["stock_sha256"],
        "candidate_sha256": base["candidate_sha256"],
        "normalized_match": all(contents.values()) and all(reloc.values()) and tags["match"],
        "content_sections": contents,
        "relocation_sections": reloc,
        "allocation_tag_line_differences": tags.get("line_differences", []),
        "build_path_aliases": PATHS,
        "anonymous_rodata_map": mapping,
        "scope": "Runtime sections and relocations, with named function ordering, verified anonymous ranges, "
                 "two build-path strings, allocation-tag line numbers and jump-record ordering normalized. "
                 "This does not establish hardware behavior or provider equivalence.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--require-match", action="store_true")
    args = parser.parse_args()
    result = compare_machine(args.stock, args.candidate)
    print(json.dumps(result, indent=2, sort_keys=True))
    if args.require_match and not result["normalized_match"]:
        raise SystemExit(1)
