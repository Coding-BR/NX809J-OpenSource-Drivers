#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Find direct ARM64 callers of functions missing by name in a QCACLD3 candidate."""
import argparse
from bisect import bisect_right
from collections import defaultdict
from hashlib import file_digest
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile


def read(path, wanted=None):
    with path.open("rb") as f:
        digest = file_digest(f, "sha256").hexdigest()
        f.seek(0)
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64 relocatable ELF")
        sections = list(elf.iter_sections())
        symtab = elf.get_section_by_name(".symtab")
        symbols = list(symtab.iter_symbols())
        functions = [(s["st_shndx"], s["st_value"], s["st_size"], s.name)
                     for s in symbols if s["st_info"]["type"] == "STT_FUNC"
                     and s["st_size"] and isinstance(s["st_shndx"], int)]
        names = {name for _, _, _, name in functions}
        if wanted is None:
            return digest, names, {}
        targets = defaultdict(set)
        callers = defaultdict(list)
        for idx, start, size, name in functions:
            callers[idx].append((start, start + size, name))
            if name in wanted:
                targets[(idx, start)].add(name)
        for entries in callers.values():
            entries.sort()
        starts = {idx: [entry[0] for entry in entries] for idx, entries in callers.items()}
        relocations = defaultdict(dict)
        for sec in sections:
            if sec["sh_type"] != "SHT_RELA" or sec["sh_info"] not in callers:
                continue
            for pos, info, add in struct.iter_unpack("<QQq", sec.data()):
                typ, symidx = info & 0xffffffff, info >> 32
                sym = symbols[symidx]
                idx = sym["st_shndx"]
                target = (idx, sym["st_value"] + add) if isinstance(idx, int) else None
                relocations[sec["sh_info"]][pos] = (typ, target)
        found = {name: set() for name in wanted}
        for idx, entries in callers.items():
            sec = sections[idx]
            if not sec["sh_flags"] & 4:
                continue
            data = sec.data()
            rels = relocations[idx]
            for offset in range(0, len(data) - 3, 4):
                word = struct.unpack_from("<I", data, offset)[0]
                if word & 0x7c000000 != 0x14000000:
                    continue
                if offset in rels:
                    typ, target = rels[offset]
                    if typ not in (282, 283):
                        continue
                else:
                    imm = word & 0x03ffffff
                    if imm & 0x02000000:
                        imm -= 0x04000000
                    target = (idx, offset + 4 * imm)
                if target not in targets:
                    continue
                n = bisect_right(starts[idx], offset) - 1
                if n < 0 or offset >= entries[n][1]:
                    continue
                start, _, caller = entries[n]
                for name in targets[target]:
                    found[name].add((caller, offset - start))
        return digest, names, found


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    _, stock_names, _ = read(args.stock)
    candidate_hash, candidate_names, _ = read(args.candidate)
    missing = stock_names - candidate_names
    stock_hash, _, refs = read(args.stock, missing)
    print(json.dumps({
        "scope": "Direct ARM64 B/BL references within executable sections. Indirect calls and data references are excluded.",
        "stock_sha256": stock_hash, "candidate_sha256": candidate_hash,
        "missing_by_name": {
            name: [{"caller": caller, "offset": offset, "caller_in_candidate": caller in candidate_names}
                   for caller, offset in sorted(refs[name])]
            for name in sorted(missing)
        },
    }, indent=2))


if __name__ == "__main__":
    main()
