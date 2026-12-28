#!/usr/bin/env python3
"""Compare ARM64 verbose relative bug entries, excluding source line numbers."""
import argparse
import json
import struct
from elftools.elf.elffile import ELFFile


def inspect(path):
    with open(path, "rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        section = elf.get_section_by_name("__bug_table")
        rel = elf.get_section_by_name(".rela__bug_table")
        if not section or not rel or section["sh_size"] % 12:
            raise ValueError("Expected verbose 12-byte relative bug entries")
        symbols = elf.get_section(rel["sh_link"])
        functions = [(s["st_shndx"], s["st_value"], s["st_size"], s.name)
                     for s in symbols.iter_symbols()
                     if s["st_info"]["type"] == "STT_FUNC" and isinstance(s["st_shndx"], int)]
        refs = {}
        for entry in rel.iter_relocations():
            if entry["r_info_type"] != 261:
                raise ValueError("Unexpected relocation type")
            sym = symbols.get_symbol(entry["r_info_sym"])
            refs[entry["r_offset"]] = (sym["st_shndx"], sym["st_value"] + entry["r_addend"])
        result = []
        data = section.data()
        for off in range(0, len(data), 12):
            code_section, address = refs[off]
            names = [(name, address-start) for idx, start, size, name in functions
                     if idx == code_section and start <= address < start+size]
            if not names:
                raise ValueError("Bug instruction outside a named function")
            file_section, file_offset = refs[off+4]
            file_data = elf.get_section(file_section).data()
            end = file_data.find(b"\0", file_offset)
            if end < 0:
                raise ValueError("Invalid filename")
            line, flags = struct.unpack_from("<HH", data, off+8)
            result.append({"function": names[0][0], "offset": names[0][1],
                           "file": file_data[file_offset:end].decode(),
                           "line": line, "flags": flags})
        return sorted(result, key=lambda x: (x["function"], x["offset"]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True)
    p.add_argument("--candidate", required=True)
    args = p.parse_args()
    stock, candidate = inspect(args.stock), inspect(args.candidate)
    without_lines = lambda rows: [{k: v for k, v in row.items() if k != "line"} for row in rows]
    matches = without_lines(stock) == without_lines(candidate)
    print(json.dumps({"match_ignoring_source_lines": matches, "stock": stock,
                      "candidate": candidate}, indent=2))
    if not matches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
