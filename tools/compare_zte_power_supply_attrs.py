#!/usr/bin/env python3
"""Compare compact NX809J power-supply attribute tables in AArch64 ELF files."""
import argparse
import json
from pathlib import Path
from elftools.elf.elffile import ELFFile

# Observed in the NX809J module and checked by compile-time assertions in the draft.
ENTRY_SIZE = 0x58
NAME_OFFSET = 0x08
NAME_SIZE = 0x20


def names(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL":
            raise ValueError("Expected AArch64 relocatable ELF")
        symbols = elf.get_section_by_name(".symtab").get_symbol_by_name("zte_power_supply_attrs")
        if not symbols or len(symbols) != 1:
            raise ValueError("Attribute table symbol not found or ambiguous")
        symbol = symbols[0]
        size, start = symbol["st_size"], symbol["st_value"]
        if size % ENTRY_SIZE:
            raise ValueError("Unexpected attribute entry size")
        data = elf.get_section(symbol["st_shndx"]).data()[start:start + size]
        return [data[i + NAME_OFFSET:i + NAME_OFFSET + NAME_SIZE].split(b"\0", 1)[0].decode("ascii")
                for i in range(0, size, ENTRY_SIZE)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = names(args.stock), names(args.candidate)
    result = {"entry_size": ENTRY_SIZE, "stock": stock, "candidate": candidate,
              "matching_indices": [i for i, (a, b) in enumerate(zip(stock, candidate)) if a == b],
              "identical_names_and_order": stock == candidate,
              "limitation": "Compares inline names only, not callbacks or runtime behavior."}
    print(json.dumps(result, indent=2))
    if stock != candidate:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
