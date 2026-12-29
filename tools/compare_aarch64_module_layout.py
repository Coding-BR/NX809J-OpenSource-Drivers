#!/usr/bin/env python3
"""Supplement section comparison with function, string and unwind layout checks.

For AArch64 ELF objects with ordinary 32-bit .eh_frame records. This is a
static comparison of selected runtime sections, not a device test.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import struct
from elftools.elf.elffile import ELFFile
from compare_module_runtime import compare_contents, compare_codetag_lines, inspect as inspect_relocations


def inspect_layout(path):
    with open(path, "rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        symbols = elf.get_section_by_name(".symtab")
        functions = defaultdict(lambda: defaultdict(list))
        for sym in symbols.iter_symbols():
            if (sym["st_info"]["type"] == "STT_FUNC"
                    and isinstance(sym["st_shndx"], int) and sym["st_size"]):
                functions[sym["st_shndx"]][(sym["st_value"], sym["st_size"])].append(sym.name)

        def location(index, offset):
            items = sorted(functions[index])
            for start, size in items:
                if start <= offset < start + size:
                    return ("function", tuple(sorted(functions[index][(start, size)])), offset - start)
            previous = [(start, size) for start, size in items if start + size <= offset]
            if previous:
                start, size = previous[-1]
                return ("gap", tuple(sorted(functions[index][(start, size)])), offset - start - size)
            return ("prefix", elf.get_section(index).name, offset)

        code, gaps = {}, {}
        for section_name in (".text", ".init.text", ".exit.text"):
            section = elf.get_section_by_name(section_name)
            if section is None:
                continue
            index = elf.get_section_index(section_name)
            data = section.data()
            if len(data) % 4:
                raise ValueError("Unaligned executable section")
            ordered = sorted(functions[index].items())
            first = ordered[0][0][0] if ordered else len(data)
            gaps[(section_name, "prefix")] = data[:max(0, first - 4)] if first >= 4 else data[:first]
            cursor = 0
            for number, ((start, size), names) in enumerate(ordered):
                if start < cursor or start % 4 or size % 4 or start + size > len(data):
                    raise ValueError("Overlapping or unaligned function")
                for name in names:
                    code[(section_name, name)] = (data[start:start + size],
                        data[start - 4:start] if start >= 4 else b"")
                cursor = start + size
                end = ordered[number + 1][0][0] if number + 1 < len(ordered) else len(data)
                gap = data[cursor:end]
                # The next function's four-byte prefix is checked with that function.
                if number + 1 < len(ordered) and len(gap) >= 4:
                    gap = gap[:-4]
                gaps[(section_name, tuple(sorted(names)))] = gap

        strings = elf.get_section_by_name(".rodata.str1.1")
        pool = strings.data() if strings else b""
        if pool and not pool.endswith(b"\0"):
            raise ValueError("Unterminated string pool")
        string_records = (len(pool), Counter(x for x in pool.split(b"\0") if x))

        frame = elf.get_section_by_name(".init.eh_frame")
        frame_reloc = elf.get_section_by_name(".rela.init.eh_frame")
        unwind, cies = {}, {}
        if bool(frame) != bool(frame_reloc):
            raise ValueError("Incomplete unwind relocations")
        if frame:
            data = frame.data()
            table = elf.get_section(frame_reloc["sh_link"])
            relocs = {}
            for rel in frame_reloc.iter_relocations():
                sym = table.get_symbol(rel["r_info_sym"])
                if not isinstance(sym["st_shndx"], int):
                    raise ValueError("External unwind target")
                relocs[rel["r_offset"]] = (rel["r_info_type"],
                    location(sym["st_shndx"], sym["st_value"] + rel["r_addend"]))
            used, pos = set(), 0
            while pos + 4 <= len(data):
                length = struct.unpack_from("<I", data, pos)[0]
                if length == 0:
                    if any(data[pos:]):
                        raise ValueError("Unexpected unwind trailer")
                    break
                if length == 0xffffffff or length < 8 or pos + 4 + length > len(data):
                    raise ValueError("Unsupported unwind record")
                ident = struct.unpack_from("<I", data, pos + 4)[0]
                if ident == 0:
                    cies[pos] = data[pos + 8:pos + 4 + length]
                else:
                    cie = pos + 4 - ident
                    target = relocs.get(pos + 8)
                    if cie not in cies or target is None or target[1][0] != "function" or target[1][2] != 0:
                        raise ValueError("Unsupported unwind target or CIE")
                    key = target[1][1]
                    if key in unwind:
                        raise ValueError("Duplicate unwind function")
                    unwind[key] = (target[0], cies[cie], data[pos + 12:pos + 4 + length])
                    used.add(pos + 8)
                pos += 4 + length
            if used != set(relocs):
                raise ValueError("Unaccounted unwind relocations")

        def normalize_alt(entries):
            result = []
            for origin, kind, target in entries:
                if target.startswith(".text+"):
                    offset = int(target.split("+", 1)[1], 16)
                    index = elf.get_section_index(".text")
                    loc = location(index, offset)
                    target = (repr(loc), elf.get_section(index).data()[offset:offset + 4].hex())
                result.append((origin, kind, str(target)))
            return sorted(result)

        relocations = inspect_relocations(path)
        alt = normalize_alt(relocations.pop(".rela.altinstructions", []))
        relocations.pop(".rela.init.eh_frame", None)
        return code, gaps, string_records, unwind, Counter(cies.values()), alt, relocations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True)
    parser.add_argument("--candidate", required=True)
    args = parser.parse_args()
    a, b = inspect_layout(args.stock), inspect_layout(args.candidate)
    contents = compare_contents(args.stock, args.candidate)
    checks = dict(zip(("function_bytes_and_prefixes", "executable_gaps",
                       "string_pool_records", "unwind_records", "unwind_cies",
                       "alternative_instruction_relocations", "other_relocations"),
                      (x == y for x, y in zip(a, b))))
    checks["allocation_tags_normalized"] = compare_codetag_lines(args.stock, args.candidate)["match"]
    checks["other_section_contents"] = all(v for k, v in contents.items()
        if k not in (".text", ".init.text", ".exit.text", ".rodata.str1.1", ".init.eh_frame",
                     ".codetag.alloc_tags"))
    print(json.dumps({"scope": "Selected static sections with layout normalization. No device test.",
                      "stock_sha256": hashlib.sha256(open(args.stock, "rb").read()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(open(args.candidate, "rb").read()).hexdigest(),
                      "checks": checks, "layout_match": all(checks.values())}, indent=2))


if __name__ == "__main__":
    main()
