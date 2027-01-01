#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the function comparator against an unchanged and a modified ELF."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from tempfile import TemporaryDirectory

from elftools.elf.elffile import ELFFile
from compare_zte_tpd_functions import inspect


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    args = parser.parse_args()
    symbol = "syna_tcm_get_dynamic_config"
    with args.stock.open("rb") as stream:
        elf = ELFFile(stream)
        target = elf.get_section_by_name(".symtab").get_symbol_by_name(symbol)[0]
        offset = elf.get_section(target["st_shndx"])["sh_offset"] + target["st_value"]
        symtab = elf.get_section_by_name(".symtab")
        module_index, module = next((i, s) for i, s in enumerate(symtab.iter_symbols())
                                    if s.name == "__this_module")
        if elf.elfclass != 64 or not elf.little_endian or module["st_value"] != 0:
            raise ValueError("Expected a zero-offset ELF64 __this_module")
        module_shndx_offset = symtab["sh_offset"] + module_index * symtab["sh_entsize"] + 6
    original = inspect(args.stock)
    repeatable = original == inspect(args.stock)
    with TemporaryDirectory() as temp:
        modified = Path(temp) / "modified.ko"
        data = bytearray(args.stock.read_bytes())
        data[offset:offset + 4] = bytes.fromhex("1f2003d5")
        modified.write_bytes(data)
        changed = inspect(modified)
        # An intermediate object leaves __this_module undefined until Kbuild links.
        data = bytearray(args.stock.read_bytes())
        struct.pack_into("<H", data, module_shndx_offset, 0)
        modified.write_bytes(data)
        module_reference_equivalent = original == inspect(modified)
    detected = original[symbol] != changed[symbol]
    report = dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                  repeatable=repeatable, changed_instruction_detected=detected,
                  module_reference_equivalent=module_reference_equivalent,
                  match=repeatable and detected and module_reference_equivalent, device_access=False)
    print(json.dumps(report, indent=2))
    if not report["match"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
