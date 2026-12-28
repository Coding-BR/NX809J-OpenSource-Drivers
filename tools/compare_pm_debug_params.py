#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare parameter names, permissions, callbacks and arguments in two ELFs."""
import argparse
import json
from pathlib import Path
from elftools.elf.elffile import ELFFile


def inspect(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64" and elf.little_endian
        syms = elf.get_section_by_name(".symtab")
        params = elf.get_section_by_name("__param")
        assert params and params["sh_size"] % 40 == 0
        relocations = {}
        for section in elf.iter_sections():
            if section["sh_type"] != "SHT_RELA":
                continue
            index = section["sh_info"]
            table = elf.get_section(section["sh_link"])
            for rel in section.iter_relocations():
                if rel["r_info_type"] != 257:
                    continue
                sym = table.get_symbol(rel["r_info_sym"])
                relocations[index, rel["r_offset"]] = (
                    sym["st_shndx"], sym["st_value"] + rel["r_addend"], sym.name)

        def target(index, offset):
            return relocations.get((index, offset))

        def name(ref):
            if ref is None:
                return None
            index, offset, external = ref
            if not isinstance(index, int):
                return external
            matches = [s for s in syms.iter_symbols()
                       if s["st_shndx"] == index and s["st_value"] == offset and s.name
                       and s["st_info"]["type"] in ("STT_FUNC", "STT_OBJECT")]
            return min((s.name for s in matches), key=len, default=external or None)

        result = {}
        index = elf.get_section_index("__param")
        data = params.data()
        for offset in range(0, len(data), 40):
            idx, pos, _ = target(index, offset)
            param_name = elf.get_section(idx).data()[pos:].split(b"\0", 1)[0].decode()
            ops_idx, ops_pos, ops_name = target(index, offset + 16)
            if isinstance(ops_idx, int):
                setter = name(target(ops_idx, ops_pos + 8))
                getter = name(target(ops_idx, ops_pos + 16))
            else:
                assert ops_name == "param_ops_int"
                setter, getter = "param_set_int", "param_get_int"
            result[param_name] = {
                "permissions": int.from_bytes(data[offset + 24:offset + 26], "little"),
                "level": data[offset + 26], "flags": data[offset + 27],
                "set": setter, "get": getter, "arg": name(target(index, offset + 32)),
            }
        return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = inspect(a.stock), inspect(a.candidate)
    differences = {n: {"stock": stock.get(n), "candidate": candidate.get(n)}
                   for n in sorted(stock.keys() | candidate.keys()) if stock.get(n) != candidate.get(n)}
    print(json.dumps({"stock_count": len(stock), "candidate_count": len(candidate),
                      "matching": len(stock.keys() & candidate.keys()) - len(differences),
                      "differences": differences, "parameters": candidate}, indent=2))
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
