#!/usr/bin/env python3
"""Compare a stock and reconstructed zte_power_supply without loading modules.

Requires pyelftools, kmod's modprobe and modinfo. KCFI checks compare the
32-bit prefix of AArch64 exported functions, not full type layouts.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess

from elftools.elf.elffile import ELFFile


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    output = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc.lower() for crc, name in
            (line.split() for line in output.splitlines() if line.strip())}


def elf_exports(path, names):
    result = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL":
            raise ValueError("Expected AArch64 relocatable ELF")
        symbols = elf.get_section_by_name(".symtab")
        if not symbols:
            raise ValueError("Missing symbol table")
        for name in sorted(names):
            entries = symbols.get_symbol_by_name(name) or []
            entries = [s for s in entries if isinstance(s["st_shndx"], int)]
            if len(entries) != 1:
                result[name] = None
                continue
            symbol = entries[0]
            kind = symbol["st_info"]["type"]
            prefix = None
            if kind == "STT_FUNC" and symbol["st_value"] >= 4:
                section = elf.get_section(symbol["st_shndx"])
                if section["sh_flags"] & 4:
                    offset = symbol["st_value"] - 4
                    prefix = f"0x{struct.unpack_from('<I', section.data(), offset)[0]:08x}"
            export = symbols.get_symbol_by_name("__ksymtab_" + name) or []
            section_name = None
            if len(export) == 1 and isinstance(export[0]["st_shndx"], int):
                section_name = elf.get_section(export[0]["st_shndx"]).name
            result[name] = {"type": kind, "binding": symbol["st_info"]["bind"],
                            "object_size": symbol["st_size"] if kind == "STT_OBJECT" else None,
                            "export_section": section_name, "kcfi": prefix}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--modules", type=Path, required=True,
                        help="Directory of independently collected device modules")
    args = parser.parse_args()
    stock = versions(args.stock, "--show-exports")
    candidate = versions(args.candidate, "--show-exports")
    names = stock.keys() | candidate.keys()
    a, b = elf_exports(args.stock, names), elf_exports(args.candidate, names)
    exports = {}
    for name in sorted(names):
        exports[name] = {"stock_crc": stock.get(name), "candidate_crc": candidate.get(name),
                         "stock_elf": a[name], "candidate_elf": b[name]}
    consumers = {}
    files = sorted(args.modules.glob("*.ko"))
    if not files:
        parser.error("No collected modules")
    for path in files:
        imports = versions(path, "--show-modversions")
        used = {name: {"requested": crc, "matches_stock": crc == stock[name],
                       "matches_candidate": crc == candidate.get(name)}
                for name, crc in imports.items() if name in stock}
        if used:
            license_name = subprocess.check_output(["modinfo", "-F", "license", str(path)],
                                                   text=True).strip()
            consumers[path.name] = {"license": license_name, "imports": used}
    si = versions(args.stock, "--show-modversions")
    ci = versions(args.candidate, "--show-modversions")
    report = {
        "stock_sha256": sha256(args.stock), "candidate_sha256": sha256(args.candidate),
        "stock_export_count": len(stock), "candidate_export_count": len(candidate),
        "matching_export_crcs": sum(stock[n] == candidate.get(n) for n in stock),
        "matching_function_kcfi": sum(
            bool(a[n] and b[n] and a[n]["kcfi"] and a[n]["kcfi"] == b[n]["kcfi"])
            for n in stock),
        "export_details": exports, "stock_import_count": len(si),
        "candidate_import_count": len(ci),
        "import_differences": {n: {"stock": si.get(n), "candidate": ci.get(n)}
                               for n in sorted(si.keys() | ci.keys()) if si.get(n) != ci.get(n)},
        "collected_module_count": len(files), "consumers": consumers,
        "limitations": ["CRC and KCFI matches do not prove object layout or behavior.",
                        "Collected modules may include unloaded modules.",
                        "No module was loaded or modified by this audit."],
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
