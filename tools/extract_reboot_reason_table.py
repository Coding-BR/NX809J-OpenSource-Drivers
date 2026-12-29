#!/usr/bin/env python3
"""Read the reboot reason table from a verified ARM64 stock module."""
import argparse
import hashlib
import json
from pathlib import Path
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection


def extract(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise SystemExit("Expected little-endian ARM64 ELF")
        symbols = elf.get_section_by_name(".symtab")
        table = next(s for s in symbols.iter_symbols() if s.name == "reasons")
        section = elf.get_section(table["st_shndx"])
        start, size = table["st_value"] - section["sh_addr"], table["st_size"]
        if size % 16:
            raise SystemExit("Unexpected table size")
        data, commands = section.data(), {}
        for relsec in elf.iter_sections():
            if not isinstance(relsec, RelocationSection) or relsec["sh_info"] != table["st_shndx"]:
                continue
            relsyms = elf.get_section(relsec["sh_link"])
            for rel in relsec.iter_relocations():
                offset = rel["r_offset"] - start
                if not 0 <= offset < size:
                    continue
                if offset % 16 or rel["r_info_type"] != 257:
                    raise SystemExit("Unexpected table relocation")
                target = relsyms.get_symbol(rel["r_info_sym"])
                if not isinstance(target["st_shndx"], int):
                    raise SystemExit("Undefined command string")
                strings = elf.get_section(target["st_shndx"]).data()
                pos = target["st_value"] + rel["r_addend"]
                commands[offset] = strings[pos:].split(b"\0", 1)[0].decode("ascii")
        entries = []
        for offset in range(0, size, 16):
            reason = data[start + offset + 8]
            if offset == size - 16:
                if offset in commands or reason:
                    raise SystemExit("Missing table terminator")
                continue
            if offset not in commands:
                raise SystemExit("Missing command relocation")
            entries.append({"command": commands[offset], "reason": reason})
        return {"stock_sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "entries": entries}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    a.output.write_text(json.dumps(extract(a.stock), indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
