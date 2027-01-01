#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AArch64 FastRPC jump labels, resolving the two moved wait sites."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile

WAIT = "fastrpc_dspsignal_wait"


def normalize(path):
    with Path(path).open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian or elf["e_type"] != "ET_REL":
            raise ValueError("Expected a little-endian AArch64 relocatable module")
        symbols = elf.get_section_by_name(".symtab")
        table = elf.get_section_by_name("__jump_table")
        rel = elf.get_section_by_name(".rela__jump_table")
        if table is None or rel is None or table["sh_size"] % 16:
            raise ValueError("Unexpected jump table layout")
        functions = {}
        for sym in symbols.iter_symbols():
            if sym["st_info"]["type"] == "STT_FUNC" and sym["st_size"] and isinstance(sym["st_shndx"], int):
                functions.setdefault(sym["st_shndx"], []).append(
                    (sym["st_value"], sym["st_size"], sym.name))
        def location(symbol, addend):
            idx, pos = symbol["st_shndx"], symbol["st_value"] + addend
            if not isinstance(idx, int):
                return None, symbol.name, addend
            choices = [(size, name, pos - start) for start, size, name in functions.get(idx, [])
                       if start <= pos < start + size]
            if choices:
                _, name, offset = min(choices)
                return idx, name, offset
            return idx, elf.get_section(idx).name, pos

        def resolve(item):
            sym = symbols.get_symbol(item["r_info_sym"])
            return sym, item["r_addend"]

        text_relocations = {}
        for name in (".rela.text", ".rela.init.text", ".rela.exit.text"):
            section = elf.get_section_by_name(name)
            if section:
                text_relocations[section["sh_info"]] = list(section.iter_relocations())

        def trace_label(idx, target):
            found = []
            for r in text_relocations.get(idx, []):
                if not target <= r["r_offset"] < target + 0x80 or r["r_info_type"] != 275:
                    continue
                sym, addend = resolve(r)
                si = sym["st_shndx"]
                if not isinstance(si, int) or elf.get_section(si).name != ".rodata.str1.1":
                    continue
                data = elf.get_section(si).data()
                pos = sym["st_value"] + addend
                end = data.find(b"\0", pos)
                if 0 <= pos <= end and data[pos:end] in (b"wait", b"wakeup"):
                    found.append(data[pos:end].decode("ascii"))
            if len(found) != 1:
                raise ValueError("Cannot identify a unique wait trace label")
            return found[0]

        entries = {r["r_offset"]: r for r in rel.iter_relocations()}
        expected = {off + delta for off in range(0, table["sh_size"], 16) for delta in (0, 4, 8)}
        if set(entries) != expected:
            raise ValueError("Incomplete or extra jump relocations")
        result, moved = [], []
        raw_table = table.data()
        for off in range(0, table["sh_size"], 16):
            code, target, key = (entries[off + delta] for delta in (0, 4, 8))
            if [r["r_info_type"] for r in (code, target, key)] != [261, 261, 260]:
                raise ValueError("Unexpected jump relocation types")
            cs, ca = resolve(code)
            ts, ta = resolve(target)
            ks, ka = resolve(key)
            ci, cn, co = location(cs, ca)
            ti, tn, to = location(ts, ta)
            if ci is None or ci != ti or cn != tn:
                raise ValueError("Jump site and target are not in the same function")
            code_pos, target_pos = cs["st_value"] + ca, ts["st_value"] + ta
            data = elf.get_section(ci).data()
            opcode, = struct.unpack_from("<I", data, code_pos)
            if opcode != 0xd503201f:
                if opcode & 0xfc000000 != 0x14000000:
                    raise ValueError("Unexpected jump instruction")
                displacement = opcode & 0x03ffffff
                if displacement & 0x02000000:
                    displacement -= 0x04000000
                if code_pos + displacement * 4 != target_pos:
                    raise ValueError("Encoded branch disagrees with relocation")
            first, = struct.unpack_from("<I", data, target_pos)
            if cn == WAIT and first & 0xffffffe0 != 0xd5384100:
                raise ValueError("Wait trace target is not the SP_EL0 entry")
            ki, kn, ko = location(ks, ka)
            # Key identity is retained even when the two code offsets move.
            key_id = (kn, ko)
            if cn == WAIT:
                label = trace_label(ti, target_pos)
                site = (cn, label, "nop" if opcode == 0xd503201f else "branch")
                moved.append(dict(label=label, site_offset=co, target_offset=to,
                                  instruction=f"{opcode:08x}", key=list(key_id)))
            else:
                site = (cn, co, to, "nop" if opcode == 0xd503201f else "branch")
            result.append((site, key_id, raw_table[off:off+16].hex()))
        if sorted(x["label"] for x in moved) != ["wait", "wakeup"]:
            raise ValueError("Expected both wait trace sites exactly once")
        return sorted(result, key=repr), moved


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    stock, old_sites = normalize(a.stock)
    candidate, new_sites = normalize(a.candidate)
    same = stock == candidate
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          entries=[len(stock), len(candidate)], match=same,
                          wait_sites=dict(stock=old_sites, candidate=new_sites),
                          limitations=["Only wait trace site offsets are normalized by their referenced labels.",
                                       "Other jump offsets, key identities, instructions and table bytes are checked.",
                                       "This does not establish full executable equivalence."]), indent=2))
    if not same:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
