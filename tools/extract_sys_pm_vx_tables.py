#!/usr/bin/env python3
"""Read sys_pm_vx platform tables from AArch64 ELF relocations on the host."""
import argparse
import json
from elftools.elf.elffile import ELFFile

def tables(path):
    with open(path, "rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian or elf.elfclass != 64:
            raise ValueError("Expected little-endian AArch64 ELF64")
        symbols = list(elf.get_section_by_name(".symtab").iter_symbols())
        rel = elf.get_section_by_name(".rela.rodata")
        symtab = elf.get_section(rel["sh_link"])
        relocations = {r["r_offset"]: r for r in rel.iter_relocations()}
        def target(offset):
            r = relocations.get(offset)
            if r is None:
                return None
            if r["r_info_type"] != 257:
                raise ValueError("Expected ABS64 relocation")
            sym = symtab.get_symbol(r["r_info_sym"])
            return sym["st_shndx"], sym["st_value"] + r["r_addend"]
        def string(offset):
            dest = target(offset)
            if dest is None:
                return None
            index, start = dest
            data = elf.get_section(index).data()
            return data[start:data.index(0, start)].decode("ascii")
        result = {}
        offsets = {}
        for sym in symbols:
            if not sym.name.startswith("drv_names_"):
                continue
            if sym["st_size"] != 2 * 29 * 8:
                raise ValueError("Unexpected table size")
            offsets[sym["st_value"]] = sym.name
            rows = []
            for row in range(2):
                values = [string(sym["st_value"] + (row * 29 + i) * 8) for i in range(29)]
                end = values.index("")
                if any(v is not None for v in values[end+1:]):
                    raise ValueError("Nonempty table after terminator")
                rows.append(values[:end+1])
            result[sym.name] = {"cxpc": rows[0], "aoss": rows[1]}
        match = next(s for s in symbols if s.name == "drv_match_table")
        data = elf.get_section(match["st_shndx"]).data()
        if match["st_size"] != 7 * 200:
            raise ValueError("Unexpected compatible table size")
        compatible = {}
        for i in range(6):
            start = match["st_value"] + i * 200
            name = data[start+64:start+192].split(b"\0", 1)[0].decode("ascii")
            dest = target(start + 192)
            compatible[name] = offsets[dest[1]]
        return {"tables": result, "compatible": compatible}

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("stock")
p.add_argument("--candidate")
a = p.parse_args()
stock = tables(a.stock)
if a.candidate and stock != tables(a.candidate):
    raise SystemExit("Platform tables differ")
print(json.dumps({"match": True if a.candidate else None, **stock}, indent=2, sort_keys=True))
