#!/usr/bin/env python3
"""Inspect zlog registration descriptors and KCFI callbacks in local ARM64 modules."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile

EXPORTS = {"zlog_client_notify", "zlog_client_record", "zlog_register_client",
           "zlog_unregister_client", "zlog_reset_client"}
CONSUMERS = ("fp_goodix", "qcom_q6v5", "qti_battery_charger", "st54jnfc",
             "zlog_test", "zte_led", "zte_tpd")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, flag):
    lines = subprocess.check_output(["modprobe", flag, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in lines.splitlines())}


def export_kcfi(path):
    result = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            if sym.name not in EXPORTS or not isinstance(sym["st_shndx"], int):
                continue
            offset = sym["st_value"]
            if offset < 4:
                raise ValueError("Missing KCFI prefix")
            code = elf.get_section(sym["st_shndx"]).data()
            result[sym.name] = f"0x{int.from_bytes(code[offset-4:offset], 'little'):08x}"
    if set(result) != EXPORTS:
        raise ValueError("Missing exported function KCFI")
    return result


def callback_check(path, objdump):
    listing = subprocess.check_output([objdump, "-d", "--no-show-raw-insn", str(path)], text=True)
    match = re.search(r"<zlog_comm_write>:(.*?)(?=\n[0-9a-f]+ <|\Z)", listing, re.S)
    if not match:
        raise ValueError("Missing zlog_comm_write in " + str(path))
    body = match.group(1)
    low = re.search(r"movk\s+w17, #0x([0-9a-f]+)\s*\n[^\n]*movk\s+w17, #0x([0-9a-f]+), lsl #16", body)
    if not low or not re.search(r"\bblr\s+x", body):
        raise ValueError("Cannot identify KCFI indirect call check in " + str(path))
    return int(low.group(2) + low.group(1), 16)


def inspect_consumer(path, expected, cfi):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian ARM64")
        symbols = elf.get_section_by_name(".symtab")
        by_section = {}
        for section in elf.iter_sections():
            if section["sh_type"] == "SHT_RELA":
                by_section[section["sh_info"]] = {
                    r["r_offset"]: r for r in section.iter_relocations()}

        def target(rel):
            sym = symbols.get_symbol(rel["r_info_sym"])
            return sym["st_shndx"], sym["st_value"] + rel["r_addend"], sym.name

        def pointer(sh, offset):
            rel = by_section.get(sh, {}).get(offset)
            if rel is None:
                raw = elf.get_section(sh).data()[offset:offset+8]
                if len(raw) != 8 or any(raw):
                    raise ValueError("Unresolved nonzero pointer")
                return None
            if rel["r_info_type"] != 257:
                raise ValueError("Expected R_AARCH64_ABS64")
            section, value, _ = target(rel)
            if not isinstance(section, int):
                raise ValueError("External descriptor pointer")
            return section, value

        descriptors = []
        for sh, rels in by_section.items():
            section = elf.get_section(sh)
            if not section["sh_flags"] & 4:
                continue
            for offset, rel in rels.items():
                sym = symbols.get_symbol(rel["r_info_sym"])
                if sym.name != "zlog_register_client":
                    continue
                if rel["r_info_type"] != 283 or offset-8 not in rels or offset-4 not in rels:
                    raise ValueError("Unrecognized register call sequence")
                code = section.data()
                adrp = int.from_bytes(code[offset-8:offset-4], "little")
                add = int.from_bytes(code[offset-4:offset], "little")
                if adrp & 0x9f00001f != 0x90000000 or add & 0xffc003ff != 0x91000000:
                    raise ValueError("Expected ADRP/ADD into x0")
                ds, pos, _ = target(rels[offset-4])
                if not isinstance(ds, int):
                    raise ValueError("External descriptor")
                data = elf.get_section(ds).data()[pos:pos+0x30]
                if len(data) != 0x30:
                    raise ValueError("Short descriptor")
                names = []
                for field in (8, 16, 24, 32):
                    ptr = pointer(ds, pos+field)
                    if ptr is None:
                        names.append(None)
                    else:
                        ns, np = ptr
                        raw = elf.get_section(ns).data()[np:].split(b"\0", 1)[0]
                        names.append(raw.decode("utf-8", errors="replace"))
                if not names[0]:
                    raise ValueError("Missing client name")
                ops = pointer(ds, pos+0x28)
                callback_hash = None
                if ops:
                    os, op = ops
                    callback = pointer(os, op+8)
                    if callback:
                        cs, cp = callback
                        if cp < 4:
                            raise ValueError("Missing KCFI prefix")
                        callback_hash = int.from_bytes(elf.get_section(cs).data()[cp-4:cp], "little")
                        if callback_hash != cfi:
                            raise ValueError("KCFI callback mismatch")
                descriptors.append({"module_no": int.from_bytes(data[:4], "little"),
                                    "name": names[0], "optional_names_present": [n is not None for n in names[1:]],
                                    "callback_kcfi": f"0x{callback_hash:08x}" if callback_hash is not None else None})
    imports = versions(path, "--show-modversions")
    checked = {k: imports[k] for k in sorted(EXPORTS & imports.keys())}
    if not descriptors or not checked or any(expected[k] != v for k, v in checked.items()):
        raise ValueError("Missing descriptors or incompatible stock CRCs")
    return {"sha256": sha(path), "stock_import_crcs": checked, "descriptors": descriptors}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory", required=True, type=Path)
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--candidate", required=True, type=Path)
    p.add_argument("--objdump", default="llvm-objdump")
    p.add_argument("--additional-consumer", action="append", default=[],
                   help="Also inspect a named module in the directory")
    args = p.parse_args()
    if any(not re.fullmatch(r"[A-Za-z0-9_]+", n) for n in args.additional_consumer):
        p.error("Additional consumer names must contain only letters, digits or underscores")
    consumers = tuple(dict.fromkeys(CONSUMERS + tuple(args.additional_consumer)))
    exports = versions(args.stock, "--show-exports")
    if set(exports) != EXPORTS:
        raise SystemExit("Unexpected stock exports")
    old = callback_check(args.stock, args.objdump)
    new = callback_check(args.candidate, args.objdump)
    if old != new:
        raise SystemExit("Callback KCFI mismatch")
    stock_kcfi, candidate_kcfi = export_kcfi(args.stock), export_kcfi(args.candidate)
    if stock_kcfi != candidate_kcfi:
        raise SystemExit("Exported function KCFI mismatch")
    result = {"stock_sha256": sha(args.stock), "candidate_sha256": sha(args.candidate),
              "callback_kcfi": f"0x{old:08x}", "export_kcfi": stock_kcfi,
              "stock_exports": exports,
              "consumers": {n: inspect_consumer(args.directory / (n + ".ko"), exports, old)
                            for n in consumers},
              "scope": "Static descriptor and callback checks only; full ABI and runtime unproven"}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
