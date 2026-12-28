#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare QMI element descriptors recursively in two ARM64 ELF objects."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile

NAMES = tuple("qmi_uaudio_stream_" + name + "_msg_v01_ei"
              for name in ("req", "resp", "ind"))


class Descriptors:
    def __init__(self, path):
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            assert elf["e_machine"] == "EM_AARCH64" and elf.little_endian
            self.sections = {i: sec.data() for i, sec in enumerate(elf.iter_sections())
                             if sec["sh_type"] == "SHT_PROGBITS" and sec["sh_flags"] & 2}
            syms = elf.get_section_by_name(".symtab")
            self.symbols = {sym.name: (sym["st_shndx"], sym["st_value"])
                            for sym in syms.iter_symbols()
                            if isinstance(sym["st_shndx"], int)}
            self.relocs = {}
            for sec in elf.iter_sections():
                if sec["sh_type"] != "SHT_RELA":
                    continue
                target = sec["sh_info"]
                for rel in sec.iter_relocations():
                    sym = syms.get_symbol(rel["r_info_sym"])
                    idx = sym["st_shndx"]
                    value = ((idx, sym["st_value"] + rel["r_addend"])
                             if isinstance(idx, int) else sym.name)
                    self.relocs[target, rel["r_offset"]] = value

    def read(self, section, offset, ancestors=()):
        location = (section, offset)
        assert location not in ancestors, "Recursive descriptor"
        result = []
        data = self.sections[section]
        for i in range(256):
            pos = offset + 32 * i
            kind, length, size, array = struct.unpack_from("<4I", data, pos)
            tlv = data[pos + 16]
            field_offset, = struct.unpack_from("<I", data, pos + 20)
            nested = self.relocs.get((section, pos + 24))
            if isinstance(nested, tuple):
                nested = self.read(*nested, ancestors + (location,))
            result.append([kind, length, size, array, tlv, field_offset, nested])
            if kind == 0:
                return result
        raise ValueError("Unterminated descriptor")

    def get(self, name):
        return self.read(*self.symbols[name])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = Descriptors(args.stock), Descriptors(args.candidate)
    results = {}
    for name in NAMES:
        a, b = stock.get(name), candidate.get(name)
        results[name] = dict(match=a == b, stock=a, candidate=b)
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          descriptors=results), indent=2))
    if not all(item["match"] for item in results.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
