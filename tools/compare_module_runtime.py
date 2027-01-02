#!/usr/bin/env python3
"""Compare selected AArch64 runtime sections and relocations by symbol identity."""
import argparse
import json
import hashlib
from pathlib import Path
import re
import struct
from elftools.elf.elffile import ELFFile

# Exclude build metadata, version tables and debug information.
CONTENT_SECTIONS = (".text", ".init.text", ".exit.text", ".data", "__jump_table",
                    ".init.data", ".exit.data", ".codetag.alloc_tags", ".rodata",
                    ".rodata.str1.1", ".data..percpu", ".bss", ".init.eh_frame",
                    ".altinstructions", ".gnu.linkonce.this_module")
SECTIONS = (".rela.text", ".rela.init.text", ".rela.exit.text", ".rela.data",
            ".rela__jump_table", ".rela.init.data", ".rela.exit.data",
            ".rela.codetag.alloc_tags", ".rela.rodata", ".rela.init.eh_frame",
            ".rela.altinstructions", ".rela.gnu.linkonce.this_module")


def inspect(path, aliases=None, anonymous_rodata=None, extra_sections=()):
    aliases = aliases or {}
    with open(path, "rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64 ELF")
        symtab = elf.get_section_by_name(".symtab")
        objects = {}
        for sym in symtab.iter_symbols():
            idx = sym["st_shndx"]
            if (isinstance(idx, int) and sym["st_size"] and
                    sym["st_info"]["type"] in ("STT_FUNC", "STT_OBJECT")):
                objects.setdefault(idx, []).append((sym["st_value"], sym["st_size"], sym.name))

        def identity(idx, offset):
            section = elf.get_section(idx)
            if section.name == ".rodata" and anonymous_rodata:
                for entry in anonymous_rodata:
                    start = entry["candidate_offset"]
                    if start <= offset < start + entry["size"]:
                        return f".rodata+{entry['stock_offset'] + offset - start:x}"
            if section.name in (".rodata.str1.1", "__tracepoints_strings"):
                data = section.data()
                end = data.find(b"\0", offset)
                if 0 <= offset < len(data) and end >= offset:
                    return "string:" + data[offset:end].hex()
            for start, size, name in sorted(objects.get(idx, []), key=lambda x: x[1]):
                if start <= offset < start + size:
                    # Kbuild-generated addressable symbol counters change with module metadata.
                    name = re.sub(r"(__UNIQUE_ID___addressable_(?:init|cleanup)_module)\d+$", r"\1", name)
                    name = aliases.get(name, name)
                    return f"{name}+{offset-start:x}"
            return f"{section.name}+{offset:x}"

        result = {}
        for name in (*SECTIONS, *extra_sections):
            section = elf.get_section_by_name(name)
            entries = []
            if section:
                idx = section["sh_info"]
                table = elf.get_section(section["sh_link"])
                for rel in section.iter_relocations():
                    sym = table.get_symbol(rel["r_info_sym"])
                    target_idx = sym["st_shndx"]
                    addend = rel["r_addend"]
                    target = (identity(target_idx, sym["st_value"] + addend)
                              if isinstance(target_idx, int)
                              else f"{sym.name}+{addend:x}")
                    entries.append((identity(idx, rel["r_offset"]), rel["r_info_type"], target))
            result[name] = sorted(entries)
        return result

def compare_contents(stock, candidate):
    with open(stock, "rb") as a, open(candidate, "rb") as b:
        first, second = ELFFile(a), ELFFile(b)
        result = {}
        for name in CONTENT_SECTIONS:
            x, y = first.get_section_by_name(name), second.get_section_by_name(name)
            if x is None and y is None:
                continue
            result[name] = bool(x and y and x.data() == y.data())
        return result

def named_objects(path, section_name, aliases=None, prefix_bytes=0, suffix_bytes=0,
                  anonymous_ranges=None, group_duplicates=False):
    """Canonicalize named objects only when all remaining bytes are zero padding."""
    aliases = aliases or {}
    with open(path, "rb") as f:
        elf = ELFFile(f)
        section = elf.get_section_by_name(section_name)
        if section is None:
            return None
        index = elf.get_section_index(section_name)
        data = section.data()
        if min(prefix_bytes, suffix_bytes) < 0 or prefix_bytes + suffix_bytes > len(data):
            raise ValueError("Invalid boundary length for " + section_name)
        covered = bytearray(len(data))
        covered[:prefix_bytes] = b"\1" * prefix_bytes
        if suffix_bytes:
            covered[-suffix_bytes:] = b"\1" * suffix_bytes
        objects = {}
        for number, (start, size) in enumerate(anonymous_ranges or []):
            if start < 0 or size <= 0 or start + size > len(data) or any(covered[start:start + size]):
                raise ValueError("Invalid anonymous range in " + section_name)
            objects[f"@anonymous:{number}"] = data[start:start + size].hex()
            covered[start:start + size] = b"\1" * size
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            if (sym["st_shndx"] != index or sym["st_info"]["type"] != "STT_OBJECT"
                    or not sym["st_size"] or not sym.name):
                continue
            start, size = sym["st_value"], sym["st_size"]
            name = aliases.get(sym.name, sym.name)
            if start + size > len(data) or any(covered[start:start + size]) or (name in objects and not group_duplicates):
                raise ValueError("Overlapping, duplicate or invalid " + section_name + " object")
            if group_duplicates:
                objects.setdefault(name, []).append(data[start:start + size].hex())
            else:
                objects[name] = data[start:start + size].hex()
            covered[start:start + size] = b"\1" * size
        if group_duplicates:
            objects = {name: sorted(value) if isinstance(value, list) else value
                       for name, value in objects.items()}
        padding = bytes(value for i, value in enumerate(data) if not covered[i])
        if any(padding):
            raise ValueError("Unidentified nonzero bytes in " + section_name)
        return {"objects": objects, "padding_size": len(padding),
                "prefix": data[:prefix_bytes].hex(),
                "suffix": data[len(data) - suffix_bytes:].hex() if suffix_bytes else ""}

def compare_named_objects(stock, candidate, section, aliases=None, prefix_bytes=0, suffix_bytes=0,
                          anonymous_rodata=None):
    try:
        ranges = anonymous_rodata if section == ".rodata" else None
        old_ranges = [(r["stock_offset"], r["size"]) for r in ranges or []]
        new_ranges = [(r["candidate_offset"], r["size"]) for r in ranges or []]
        first = named_objects(stock, section, prefix_bytes=prefix_bytes, suffix_bytes=suffix_bytes,
                              anonymous_ranges=old_ranges, group_duplicates=anonymous_rodata is not None)
        second = named_objects(candidate, section, aliases, prefix_bytes, suffix_bytes,
                               new_ranges, anonymous_rodata is not None)
        same = (first is None and second is None) or bool(first and second and
                all(first[k] == second[k] for k in ("objects", "prefix", "suffix")))
        return {"match": same, "objects": len(first["objects"]) if first else 0,
                "zero_padding_bytes": [first["padding_size"] if first else 0,
                                       second["padding_size"] if second else 0]}
    except ValueError as exc:
        return {"match": False, "reason": str(exc)}

def compare_codetag_lines(stock, candidate, aliases=None):
    """Compare 64-bit alloc tags while reporting source-line differences."""
    aliases = aliases or {}
    def tags(path, symbol_aliases):
        with open(path, "rb") as f:
            elf = ELFFile(f)
            section = elf.get_section_by_name(".codetag.alloc_tags")
            if not section:
                return {}
            idx = elf.get_section_index(".codetag.alloc_tags")
            data, result, covered = section.data(), {}, bytearray(section["sh_size"])
            for sym in elf.get_section_by_name(".symtab").iter_symbols():
                if sym["st_shndx"] != idx or sym["st_info"]["type"] != "STT_OBJECT":
                    continue
                start, size = sym["st_value"], sym["st_size"]
                if size != 40 or not re.search(r"\._alloc_tag(?:\.\d+)?$", sym.name):
                    raise ValueError("Unexpected allocation tag layout")
                if start + size > len(data) or any(covered[start:start + size]):
                    raise ValueError("Overlapping allocation tags")
                item = bytearray(data[start:start + size])
                line = struct.unpack_from("<I", item, 4)[0]
                item[4:8] = b"\0" * 4
                name = symbol_aliases.get(sym.name, sym.name)
                result.setdefault(name, []).append((bytes(item).hex(), line))
                covered[start:start + size] = b"\1" * size
            if any(value for i, value in enumerate(data) if not covered[i]):
                raise ValueError("Unidentified allocation tag bytes")
            return {name: sorted(items) for name, items in result.items()}
    try:
        a, b = tags(stock, {}), tags(candidate, aliases)
        same = a.keys() == b.keys() and all(
            [item[0] for item in a[k]] == [item[0] for item in b[k]] for k in a)
        differences = []
        for name in sorted(a.keys() & b.keys()):
            for index, (old, new) in enumerate(zip(a[name], b[name])):
                if old[1] != new[1]:
                    entry = {"symbol": name, "stock": old[1], "candidate": new[1]}
                    if len(a[name]) > 1 or len(b[name]) > 1:
                        entry["occurrence"] = index
                    differences.append(entry)
        return {"match": same, "line_differences": differences}
    except ValueError as exc:
        return {"match": False, "reason": str(exc)}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True)
    p.add_argument("--candidate", required=True)
    p.add_argument("--symbol-map", help="JSON mapping of verified candidate symbol names to stock names")
    p.add_argument("--codetag-lines", action="store_true", help="Compare allocation tags with line differences reported")
    p.add_argument("--named-data", action="store_true",
                   help="Compare data objects by name and require zero padding")
    p.add_argument("--named-bss", action="store_true",
                   help="Compare BSS objects by name and require zero padding")
    p.add_argument("--rodata-prefix-bytes", type=int, default=0,
                   help="Compare an explicitly sized unnamed .rodata prefix byte for byte")
    p.add_argument("--rodata-suffix-bytes", type=int, default=0,
                   help="Compare an explicitly sized unnamed .rodata suffix byte for byte")
    p.add_argument("--anonymous-rodata-map",
                   help="JSON ranges of anonymous .rodata verified byte for byte at both offsets")
    a = p.parse_args()
    aliases = json.loads(Path(a.symbol_map).read_text()) if a.symbol_map else {}
    anonymous = json.loads(Path(a.anonymous_rodata_map).read_text()) if a.anonymous_rodata_map else None
    stock, candidate = inspect(a.stock), inspect(a.candidate, aliases, anonymous)
    result = {}
    for name in SECTIONS:
        old, new = stock[name], candidate[name]
        result[name] = {"match": old == new, "stock_count": len(old), "candidate_count": len(new),
                        "stock_only": sorted(set(old) - set(new)),
                        "candidate_only": sorted(set(new) - set(old))}
    contents = compare_contents(a.stock, a.candidate)
    rodata = compare_named_objects(a.stock, a.candidate, ".rodata", aliases,
                                   a.rodata_prefix_bytes, a.rodata_suffix_bytes, anonymous)
    data = compare_named_objects(a.stock, a.candidate, ".data", aliases,
                                 anonymous_rodata=anonymous) if (a.symbol_map or a.named_data) else {"match": False}
    bss = compare_named_objects(a.stock, a.candidate, ".bss", aliases) if a.named_bss else {"match": False}
    tags = compare_codetag_lines(a.stock, a.candidate, aliases) if a.codetag_lines else {"match": False}
    normalized = (all(x["match"] for x in result.values()) and
                  all(match for name, match in contents.items() if name != ".rodata" and
                      not (name == ".data" and data["match"]) and
                      not (name == ".bss" and bss["match"]) and
                      not (name == ".codetag.alloc_tags" and tags["match"])) and
                  (contents.get(".rodata", True) or rodata["match"]))
    print(json.dumps({"stock_sha256": hashlib.sha256(Path(a.stock).read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(Path(a.candidate).read_bytes()).hexdigest(),
                      "match": all(x["match"] for x in result.values()) and all(contents.values()),
                      "named_rodata": rodata, "named_data": data, "named_bss": bss,
                      "allocation_tags": tags, "symbol_map": aliases,
                      "object_normalized_match": normalized,
                      "content_sections": contents, "sections": result}, indent=2))

if __name__ == "__main__":
    main()
