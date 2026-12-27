#!/usr/bin/env python3
"""Read keepout constants from the exact local NX809J stock ELF, without modifying it."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from elftools.elf.elffile import ELFFile

STOCK_SHA256 = "048f5c91ced2b51f9c6804e6f31f20e0aead17a94dc2053199bacc24ce3f5444"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stock", type=Path)
    args = parser.parse_args()
    if hashlib.sha256(args.stock.read_bytes()).hexdigest() != STOCK_SHA256:
        raise SystemExit("Unexpected stock module SHA-256")
    result = {"stock_sha256": STOCK_SHA256, "tables": {}}
    with args.stock.open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise SystemExit("Expected little-endian AArch64")
        symbols = elf.get_section_by_name(".symtab")
        for name in ("sun", "canoe"):
            symbol = symbols.get_symbol_by_name(name + "_qfprom_keepout")[0]
            section = elf.get_section(symbol["st_shndx"])
            start, size = symbol["st_value"] - section["sh_addr"], symbol["st_size"]
            if size != 20 * 12:
                raise SystemExit("Unexpected keepout layout")
            data = section.data()[start:start + size]
            rows = []
            for offset in range(0, size, 12):
                lo, hi, value = struct.unpack_from("<IIB", data, offset)
                if lo >= hi or data[offset + 9:offset + 12] != b"\0\0\0":
                    raise SystemExit("Unexpected keepout entry")
                rows.append({"start": lo, "end": hi, "value": value})
            result["tables"][name] = rows
    print(json.dumps(result, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
