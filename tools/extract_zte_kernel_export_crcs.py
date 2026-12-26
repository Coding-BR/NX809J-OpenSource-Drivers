#!/usr/bin/env python3
"""Read export CRCs from a recovered ARM64 kernel ELF with PREL32 tables.

The input ELF must be reconstructed from the intended boot Image. Table
bounds and each export's embedded name are checked before reading its CRC.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--elf", type=Path, required=True)
    parser.add_argument("--symbol", action="append", required=True)
    parser.add_argument("--witness-modules", type=Path)
    args = parser.parse_args()
    raw = args.elf.read_bytes()
    if raw[:6] != b"\x7fELF\x02\x01":
        raise SystemExit("Expected little-endian ELF64")
    hdr = struct.unpack_from("<16sHHIQQQIHHHHHH", raw)
    if hdr[2] != 183 or hdr[11] != 64:
        raise SystemExit("Expected AArch64 ELF with standard section headers")
    sections = [struct.unpack_from("<IIQQQQIIQQ", raw, hdr[6] + i * 64)
                for i in range(hdr[12])]
    shstrings = sections[hdr[13]]

    def string_at(section, offset):
        if not 0 <= offset < section[5]:
            raise ValueError("String offset outside section")
        start = section[4] + offset
        end = raw.find(b"\0", start, section[4] + section[5])
        if end < 0:
            raise ValueError("Unterminated string")
        return raw[start:end].decode("ascii")

    by_name = {string_at(shstrings, s[0]): s for s in sections}
    kernel, symtab = by_name[".kernel"], by_name[".symtab"]
    if symtab[9] != 24:
        raise SystemExit("Invalid symbol table")
    strings = sections[symtab[6]]
    symbols = {}
    for off in range(symtab[4], symtab[4] + symtab[5], 24):
        name, _, _, _, value, _ = struct.unpack_from("<IBBHQQ", raw, off)
        name = string_at(strings, name)
        if name.startswith(("__ksymtab_", "__start___ksymtab", "__stop___ksymtab",
                            "__start___kcrctab", "__stop___kcrctab")):
            symbols[name] = value
    base, size, file_offset = kernel[3], kernel[5], kernel[4]

    def at(address, count):
        delta = address - base
        if delta < 0 or delta + count > size:
            raise ValueError("Address outside kernel image")
        return file_offset + delta

    def lookup(name):
        entry = symbols.get("__ksymtab_" + name)
        if entry is None:
            return None
        for suffix in ("", "_gpl"):
            start = symbols["__start___ksymtab" + suffix]
            stop = symbols["__stop___ksymtab" + suffix]
            crc_start = symbols["__start___kcrctab" + suffix]
            crc_stop = symbols["__stop___kcrctab" + suffix]
            if not start <= entry < stop:
                continue
            if ((entry - start) % 12 or (stop - start) % 12 or
                    (crc_stop - crc_start) != ((stop - start) // 12) * 4):
                raise ValueError("Inconsistent PREL32 export tables")
            entry_off = at(entry, 12)
            name_rel = struct.unpack_from("<i", raw, entry_off + 4)[0]
            name_off = at(entry + 4 + name_rel, len(name) + 1)
            if raw[name_off:name_off + len(name) + 1] != name.encode() + b"\0":
                raise ValueError("Export name does not match entry")
            crc_address = crc_start + ((entry - start) // 12) * 4
            crc = struct.unpack_from("<I", raw, at(crc_address, 4))[0]
            return {"crc": f"0x{crc:08x}", "class": "EXPORT_SYMBOL" + suffix.upper(),
                    "entry_image_offset": hex(entry - base),
                    "crc_image_offset": hex(crc_address - base)}
        raise ValueError("Export entry outside known tables")

    selected = {name: lookup(name) for name in args.symbol}
    if any(value is None for value in selected.values()):
        raise SystemExit("Requested export missing from kernel")
    witnesses = {"checked": 0, "mismatches": []}
    if args.witness_modules:
        seen = set()
        for path in sorted(args.witness_modules.glob("*.ko")):
            output = subprocess.check_output(
                ["modprobe", "--show-modversions", str(path)], text=True)
            for line in output.splitlines():
                crc, name = line.split()
                if name in seen:
                    continue
                result = lookup(name)
                if result:
                    seen.add(name)
                    witnesses["checked"] += 1
                    if result["crc"] != crc.lower():
                        witnesses["mismatches"].append(
                            {"symbol": name, "kernel": result["crc"], "module": crc,
                             "witness": path.name})
    report = {"elf_sha256": hashlib.sha256(raw).hexdigest(),
              "kernel_image_sha256": hashlib.sha256(
                  raw[file_offset:file_offset + size]).hexdigest(),
              "selected": selected, "witnesses": witnesses}
    print(json.dumps(report, indent=2))
    if witnesses["mismatches"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
