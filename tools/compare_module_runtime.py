#!/usr/bin/env python3
"""Compare selected AArch64 runtime sections and relocations by symbol identity."""
import argparse
import json
import hashlib
from pathlib import Path
import re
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


def inspect(path):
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
            if section.name == ".rodata.str1.1":
                data = section.data()
                end = data.find(b"\0", offset)
                if 0 <= offset < len(data) and end >= offset:
                    return "string:" + data[offset:end].hex()
            for start, size, name in sorted(objects.get(idx, []), key=lambda x: x[1]):
                if start <= offset < start + size:
                    # Kbuild-generated addressable symbol counters change with module metadata.
                    name = re.sub(r"(__UNIQUE_ID___addressable_(?:init|cleanup)_module)\d+$", r"\1", name)
                    return f"{name}+{offset-start:x}"
            return f"{section.name}+{offset:x}"

        result = {}
        for name in SECTIONS:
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

def named_rodata(path):
    """Canonicalize .rodata objects only when all remaining bytes are padding."""
    with open(path, "rb") as f:
        elf = ELFFile(f)
        section = elf.get_section_by_name(".rodata")
        if section is None:
            return None
        index = elf.get_section_index(".rodata")
        data = section.data()
        covered = bytearray(len(data))
        objects = {}
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            if (sym["st_shndx"] != index or sym["st_info"]["type"] != "STT_OBJECT"
                    or not sym["st_size"] or not sym.name):
                continue
            start, size = sym["st_value"], sym["st_size"]
            if start + size > len(data) or any(covered[start:start + size]) or sym.name in objects:
                raise ValueError("Overlapping, duplicate or invalid .rodata object")
            objects[sym.name] = data[start:start + size].hex()
            covered[start:start + size] = b"\1" * size
        padding = bytes(value for i, value in enumerate(data) if not covered[i])
        if any(padding):
            raise ValueError("Unidentified nonzero .rodata bytes")
        return {"objects": objects, "padding_size": len(padding)}

def compare_named_rodata(stock, candidate):
    try:
        first, second = named_rodata(stock), named_rodata(candidate)
        return {"match": first == second, "objects": len(first["objects"]) if first else 0}
    except ValueError as exc:
        return {"match": False, "reason": str(exc)}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True)
    p.add_argument("--candidate", required=True)
    a = p.parse_args()
    stock, candidate = inspect(a.stock), inspect(a.candidate)
    result = {}
    for name in SECTIONS:
        old, new = stock[name], candidate[name]
        result[name] = {"match": old == new, "stock_count": len(old), "candidate_count": len(new),
                        "stock_only": sorted(set(old) - set(new)),
                        "candidate_only": sorted(set(new) - set(old))}
    contents = compare_contents(a.stock, a.candidate)
    rodata = compare_named_rodata(a.stock, a.candidate)
    normalized = (all(x["match"] for x in result.values()) and
                  all(match for name, match in contents.items() if name != ".rodata") and
                  (contents.get(".rodata", True) or rodata["match"]))
    print(json.dumps({"stock_sha256": hashlib.sha256(Path(a.stock).read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(Path(a.candidate).read_bytes()).hexdigest(),
                      "match": all(x["match"] for x in result.values()) and all(contents.values()),
                      "named_rodata": rodata, "object_normalized_match": normalized,
                      "content_sections": contents, "sections": result}, indent=2))

if __name__ == "__main__":
    main()
