#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare STC configuration writes with mocked configuration values."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import arm64_const as arm

CODE, CONFIG, VALUES, STACK, STOP = 0x100000, 0x200000, 0x300000, 0x400000, 0x500000
STUB = CODE + 0x800


def probe(path, layout):
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
        stream.seek(0)
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64 relocatable ELF")
        table = elf.get_section_by_name(".symtab")
        symbols = table.get_symbol_by_name("wlan_dp_stc_cfg_init") or []
        if len(symbols) != 1:
            raise ValueError("Ambiguous STC initializer")
        sym = symbols[0]
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        if size > 0x800:
            raise ValueError("Unexpected initializer size")
        body = bytearray(elf.get_section(idx).data()[start:start + size])
        calls = 0
        for sec in elf.iter_sections():
            if sec["sh_type"] != "SHT_RELA" or sec["sh_info"] != idx:
                continue
            for pos, info, add in struct.iter_unpack("<QQq", sec.data()):
                if not start <= pos < start + size:
                    continue
                if info & 0xffffffff != 283 or table.get_symbol(info >> 32).name != "cfg_psoc_get_values" or add:
                    raise ValueError("Unexpected initializer relocation")
                offset = pos - start
                struct.pack_into("<I", body, offset, 0x94000000 | (((0x800 - offset) >> 2) & 0x3ffffff))
                calls += 1
        if calls != 2:
            raise ValueError("Expected two configuration reads")

    cases = {}
    for stc in (0, 1):
        for rtpm in (0, 1):
            for fisa in (0, 1):
                uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
                for addr, length in ((CODE, 0x1000), (CONFIG, 0x1000), (VALUES, 0x2000),
                                     (STACK, 0x4000), (STOP, 0x1000)):
                    uc.mem_map(addr, length)
                uc.mem_write(CODE, bytes(body))
                uc.mem_write(VALUES + 0x108d, bytes([stc, rtpm]))
                uc.mem_write(CONFIG + layout["fisa"], bytes([fisa]))
                writes, reads = [], []

                def on_code(machine, pc, _size, _):
                    if pc == STUB:
                        reads.append(True)
                        machine.reg_write(arm.UC_ARM64_REG_X0, VALUES)
                        machine.reg_write(arm.UC_ARM64_REG_PC, machine.reg_read(arm.UC_ARM64_REG_X30))

                def on_write(_machine, _access, address, length, value, _):
                    writes.append({"offset": address - CONFIG, "size": length, "value": value})

                uc.hook_add(UC_HOOK_CODE, on_code)
                uc.hook_add(UC_HOOK_MEM_WRITE, on_write, begin=CONFIG, end=CONFIG + 0xfff)
                uc.reg_write(arm.UC_ARM64_REG_X0, CONFIG)
                uc.reg_write(arm.UC_ARM64_REG_X1, VALUES)
                uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
                uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
                uc.emu_start(CODE, STOP, count=1000)
                if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP or len(reads) != 2:
                    raise ValueError("Initializer did not complete")
                values = {key: uc.mem_read(CONFIG + offset, 1)[0] for key, offset in layout.items()}
                cases[f"stc{stc}_rtpm{rtpm}_fisa{fisa}"] = {"values": values, "writes": writes}
    return {"sha256": digest, "cases": cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--candidate-layout", choices=("current", "stock"), default="current")
    args = parser.parse_args()
    # Field mappings inferred from disassembly and candidate DWARF.
    stock = probe(args.stock, {"stc": 0xc8, "rtpm": 0xc9, "fisa": 0xc2})
    layout = ({"stc": 0xc8, "rtpm": 0xc9, "fisa": 0xc2} if args.candidate_layout == "stock"
              else {"stc": 0xc5, "rtpm": 0xc6, "fisa": 0xbe})
    candidate = probe(args.candidate, layout)
    mismatches = [name for name in stock["cases"]
                  if stock["cases"][name]["values"] != candidate["cases"][name]["values"]]
    print(json.dumps({"scope": "Only STC initializer with mocked reads and inferred field layouts. "
                      "Runtime consequences remain unverified.",
                      "candidate_layout": args.candidate_layout, "stock": stock,
                      "candidate": candidate, "mismatching_cases": mismatches}, indent=2))


if __name__ == "__main__":
    main()
