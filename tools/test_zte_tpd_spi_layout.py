#!/usr/bin/env python3
"""Check the NX809J zte_tpd SPI initializer and callback types without loading it."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile

# Relative offsets and KCFI type IDs from the NX809J stock SPI interface.
CALLBACKS = {
    0x28: ("syna_spi_read", 0x28a4201f),
    0x30: ("syna_spi_write", 0x28a4201f),
    0x40: ("syna_spi_enable_irq", 0x342e61b1),
    0x180: ("syna_spi_power_on", 0x5f30282b),
    0x188: ("syna_spi_hw_reset", 0x2b3cba1b),
}
SIZE = 0x190
DEFAULTS = bytearray(SIZE)
struct.pack_into("<4I", DEFAULTS, 0x10, 2, 2048, 1024, 1)
ABS64 = 257  # R_AARCH64_ABS64


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inspect(path):
    with path.open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian or elf["e_type"] != "ET_REL":
            raise ValueError("Expected a little-endian ARM64 relocatable module")
        syms = elf.get_section_by_name(".symtab")
        objects = syms.get_symbol_by_name("syna_spi_hw_if") or []
        if len(objects) != 1 or objects[0]["st_info"]["type"] != "STT_OBJECT":
            raise ValueError("Expected exactly one syna_spi_hw_if object")
        obj = objects[0]
        section = elf.get_section(obj["st_shndx"])
        start, size = obj["st_value"], obj["st_size"]
        raw = section.data()[start:start + size]
        if len(raw) != size:
            raise ValueError("Truncated SPI interface")
        callbacks = {}
        # Some stock relocations target a section plus an addend, while others
        # name the function directly. Resolve both to a defined entry point.
        targets = {}
        for offset, (name, _) in CALLBACKS.items():
            entries = [s for s in syms.get_symbol_by_name(name) or []
                       if s["st_info"]["type"] == "STT_FUNC" and isinstance(s["st_shndx"], int)]
            if len(entries) != 1:
                continue
            fn = entries[0]
            pos = fn["st_value"]
            code = elf.get_section(fn["st_shndx"])
            if not code["sh_flags"] & 4 or not 4 <= pos < code["sh_size"]:
                continue
            prefix, = struct.unpack_from("<I", code.data(), pos - 4)
            targets[(fn["st_shndx"], pos)] = name
            callbacks[name] = f"0x{prefix:08x}"
        refs = []
        for relsec in elf.iter_sections():
            if relsec["sh_type"] != "SHT_RELA" or relsec["sh_info"] != obj["st_shndx"]:
                continue
            table = elf.get_section(relsec["sh_link"])
            for relocation in relsec.iter_relocations():
                off = relocation["r_offset"] - start
                if not 0 <= off < size:
                    continue
                sym = table.get_symbol(relocation["r_info_sym"])
                address = (sym["st_shndx"], sym["st_value"] + relocation["r_addend"])
                refs.append({"offset": hex(off), "type": relocation["r_info_type"],
                             "callback": targets.get(address)})
        refs.sort(key=lambda row: int(row["offset"], 16))
        return {
            "section": section.name, "size": size, "defaults_sha256": sha(raw),
            "nonzero_bytes": {hex(i): byte for i, byte in enumerate(raw) if byte},
            "relocations": refs, "kcfi": callbacks,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    stock, new = inspect(args.stock), inspect(args.candidate)
    checks = {
        "size": stock["size"] == new["size"] == SIZE,
        "defaults": stock["defaults_sha256"] == new["defaults_sha256"] == sha(DEFAULTS),
        "relocation_count": len(stock["relocations"]) == len(new["relocations"]) == len(CALLBACKS),
    }
    for offset, (name, prefix) in CALLBACKS.items():
        ref = {"offset": hex(offset), "type": ABS64, "callback": name}
        checks[name + "_target"] = ref in stock["relocations"] and ref in new["relocations"]
        checks[name + "_kcfi"] = stock["kcfi"].get(name) == new["kcfi"].get(name) == f"0x{prefix:08x}"
    passed = all(checks.values())
    print(json.dumps({
        "stock_sha256": sha(args.stock.read_bytes()), "candidate_sha256": sha(args.candidate.read_bytes()),
        "match": passed, "case_count": len(checks), "passed": sum(checks.values()), "checks": checks,
        "stock": stock, "candidate": new, "device_access": False, "hardware_tested": False,
    }, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
