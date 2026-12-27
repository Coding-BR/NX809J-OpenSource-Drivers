#!/usr/bin/env python3
"""Compare selected AArch64 relocations by owning symbol and target identity."""
import argparse
import json
import hashlib
from pathlib import Path
import re
from elftools.elf.elffile import ELFFile

CONTENT_SECTIONS = (".text", ".init.text", ".exit.text", ".data", "__jump_table",
                    ".init.data", ".exit.data", ".codetag.alloc_tags", ".rodata",
                    ".rodata.str1.1", ".data..percpu", ".bss", ".init.eh_frame",
                    ".gnu.linkonce.this_module")
SECTIONS = (".rela.text", ".rela.init.text", ".rela.exit.text", ".rela.data",
            ".rela__jump_table", ".rela.init.data", ".rela.exit.data",
            ".rela.codetag.alloc_tags", ".rela.rodata", ".rela.init.eh_frame",
            ".rela.gnu.linkonce.this_module")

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
            result[name] = bool(x and y and x.data() == y.data())
        return result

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
    print(json.dumps({"stock_sha256": hashlib.sha256(Path(a.stock).read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(Path(a.candidate).read_bytes()).hexdigest(),
                      "match": all(x["match"] for x in result.values()) and all(contents.values()),
                      "content_sections": contents, "sections": result}, indent=2))

if __name__ == "__main__":
    main()
