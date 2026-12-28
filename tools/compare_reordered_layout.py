#!/usr/bin/env python3
"""Verify ARM64 module layouts with reordered functions, strings and unwind records."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from compare_all_function_symbols import inspect as function_symbols
from compare_module_runtime import (compare_codetag_lines, compare_contents,
                                    compare_named_objects, inspect as relocations)


def collect(path):
    result = {}
    with open(path, "rb") as handle:
        elf = ELFFile(handle)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian ARM64")
        symbols = list(elf.get_section_by_name(".symtab").iter_symbols())
        for name in (".text", ".init.text", ".exit.text"):
            section = elf.get_section_by_name(name)
            if not section:
                continue
            index = elf.get_section_index(name)
            data = section.data()
            covered = bytearray(len(data))
            functions = {}
            for symbol in symbols:
                if (symbol["st_shndx"] != index or symbol["st_info"]["type"] != "STT_FUNC"
                        or not symbol["st_size"]):
                    continue
                start, size = symbol["st_value"], symbol["st_size"]
                if start < 4 or start + size > len(data) or symbol.name in functions:
                    raise ValueError("Invalid function range: " + symbol.name)
                # The four bytes preceding each function contain the CFI type hash.
                functions[symbol.name] = data[start - 4:start + size].hex()
                covered[start - 4:start + size] = b"\1" * (size + 4)
            remaining = bytes(data[i] for i in range(len(data)) if not covered[i])
            result[name] = (functions, remaining.hex())
        strings = elf.get_section_by_name(".rodata.str1.1")
        result["strings"] = Counter(x for x in strings.data().split(b"\0") if x) if strings else Counter()
        section = elf.get_section_by_name(".init.eh_frame")
        reloc = elf.get_section_by_name(".rela.init.eh_frame")
        if not section or not reloc:
            raise ValueError("Missing unwind records")
        data = section.data()
        table = elf.get_section(reloc["sh_link"])
        refs = {r["r_offset"]: (r["r_info_type"], table.get_symbol(r["r_info_sym"]), r["r_addend"])
                for r in reloc.iter_relocations()}
        cies, frames = {}, {}
        pos = 0
        while pos < len(data):
            if pos + 4 > len(data):
                raise ValueError("Truncated unwind record")
            length = struct.unpack_from("<I", data, pos)[0]
            if not length:
                if any(data[pos:]):
                    raise ValueError("Invalid unwind terminator")
                break
            end = pos + 4 + length
            if length < 4 or end > len(data):
                raise ValueError("Invalid unwind length")
            ident = struct.unpack_from("<I", data, pos + 4)[0]
            if not ident:
                cies[pos] = data[pos:end]
            else:
                cie = pos + 4 - ident
                if cie not in cies or pos + 8 not in refs or any(data[pos + 8:pos + 12]):
                    raise ValueError("Invalid FDE reference")
                kind, symbol, addend = refs[pos + 8]
                if kind != 261:
                    raise ValueError("Unexpected unwind relocation")
                names = [s.name for s in symbols if s["st_info"]["type"] == "STT_FUNC"
                         and s["st_shndx"] == symbol["st_shndx"]
                         and s["st_value"] == symbol["st_value"] + addend]
                if len(names) != 1 or names[0] in frames:
                    raise ValueError("Ambiguous unwind target")
                frames[names[0]] = (cies[cie].hex(), data[pos + 12:end].hex())
            pos = end
        if len(refs) != len(frames):
            raise ValueError("Unaccounted unwind relocations")
        result["cies"] = Counter(cies.values())
        result["frames"] = frames
        return result


def has_nobits_bss(path):
    with open(path, "rb") as handle:
        section = ELFFile(handle).get_section_by_name(".bss")
        return section is None or section["sh_type"] == "SHT_NOBITS"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "anonymous-rodata-map"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    mapping = json.loads(args.anonymous_rodata_map.read_text())
    a, b = collect(args.stock), collect(args.candidate)
    checks = {"layout_" + k: a.get(k) == b.get(k) for k in a.keys() | b.keys()}
    checks["function_bytes"] = function_symbols(args.stock) == function_symbols(args.candidate)
    ra, rb = relocations(args.stock), relocations(args.candidate, anonymous_rodata=mapping)
    checks.update({"relocations_" + k: ra[k] == rb[k] for k in ra if k != ".rela.init.eh_frame"})
    checks["named_rodata"] = compare_named_objects(
        args.stock, args.candidate, ".rodata", anonymous_rodata=mapping)["match"]
    checks["named_bss"] = compare_named_objects(args.stock, args.candidate, ".bss")["match"]
    checks["bss_nobits"] = has_nobits_bss(args.stock) and has_nobits_bss(args.candidate)
    checks["allocation_tags"] = compare_codetag_lines(args.stock, args.candidate)["match"]
    contents = compare_contents(args.stock, args.candidate)
    permitted = {".text", ".init.text", ".exit.text", ".rodata", ".rodata.str1.1", ".init.eh_frame", ".bss"}
    checks.update({"content_" + k: v for k, v in contents.items() if k not in permitted})
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    report = {"match": all(checks.values()), "stock_sha256": sha(args.stock),
              "candidate_sha256": sha(args.candidate), "checks": dict(sorted(checks.items())),
              "unwind_functions": len(a["frames"]), "string_entries": sum(a["strings"].values()),
              "anonymous_rodata_map": mapping}
    print(json.dumps(report, indent=2, sort_keys=True))
    if not report["match"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
