#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare isolated RichTap file callbacks with mocked module references."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CODE, SERVICE, DATA, STACK, STOP = 0x100000, 0x200000, 0x300000, 0x400000, 0x500000
STOCK_SHA = "05e946134e27ef741fcbb67cdb2dcc93bf9a75f439fa341178459c3e8825187e"
NAMES = ("richtap_file_open", "richtap_file_release", "richtap_read", "richtap_write")
TARGETS = {"__this_module": DATA + 0x1000, "g_aw_haptic": DATA + 0x2000,
           "try_module_get": SERVICE, "module_put": SERVICE + 16}


def extract(path, name):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        sym = next(s for s in elf.get_section_by_name(".symtab").iter_symbols() if s.name == name)
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        code = bytearray(elf.get_section(idx).data()[start:start + size])
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != idx:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                pos = rel["r_offset"] - start
                if not 0 <= pos < size:
                    continue
                target = TARGETS[table.get_symbol(rel["r_info_sym"]).name] + rel["r_addend"]
                kind = rel["r_info_type"]
                word, = struct.unpack_from("<I", code, pos)
                if kind == 275:
                    delta = (target >> 12) - ((CODE + pos) >> 12)
                    word = (word & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 277:
                    word = (word & ~0x003ffc00) | ((target & 4095) << 10)
                elif kind == 286:
                    word = (word & ~0x003ffc00) | (((target & 4095) >> 3) << 10)
                elif kind == 283:
                    word = (word & 0xfc000000) | (((target - (CODE + pos)) >> 2) & 0x3ffffff)
                else:
                    raise ValueError("Unexpected relocation " + str(kind))
                struct.pack_into("<I", code, pos, word)
        return bytes(code)


def run(code, name, value):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for addr, size in ((CODE, 0x2000), (SERVICE, 0x1000), (DATA, 0x10000),
                       (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(addr, size)
    uc.mem_write(CODE, code)
    for address in (SERVICE, SERVICE + 16):
        uc.mem_write(address, struct.pack("<I", 0xd65f03c0))
    uc.mem_write(DATA + 0x2000, struct.pack("<Q", DATA + 0x3000))
    uc.mem_write(DATA + 0x4020, struct.pack("<Q", 0xabcdef))
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    uc.reg_write(arm.UC_ARM64_REG_X0, DATA + 0x4000 if name in ("richtap_read", "richtap_write") else DATA + 0x5000)
    uc.reg_write(arm.UC_ARM64_REG_X1, DATA + 0x4000)
    uc.reg_write(arm.UC_ARM64_REG_X2, value)
    events = []

    def service(machine, pc, size, context):
        arg = machine.reg_read(arm.UC_ARM64_REG_X0)
        if arg != DATA + 0x1000:
            raise AssertionError("Unexpected module pointer")
        events.append("try_module_get" if pc == SERVICE else "module_put")
        machine.reg_write(arm.UC_ARM64_REG_X0, value if pc == SERVICE else 0)

    uc.hook_add(UC_HOOK_CODE, service, begin=SERVICE, end=SERVICE + 16)
    uc.emu_start(CODE, STOP, count=1000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Callback did not return")
    result = uc.reg_read(arm.UC_ARM64_REG_X0)
    if name in ("richtap_file_open", "richtap_file_release"):
        result &= 0xffffffff
    return {"return": result, "private_data": struct.unpack("<Q", uc.mem_read(DATA + 0x4020, 8))[0],
            "events": events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock_sha = hashlib.sha256(a.stock.read_bytes()).hexdigest()
    if stock_sha != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    cases = []
    for name in NAMES:
        old, new = extract(a.stock, name), extract(a.candidate, name)
        values = (0, 1) if name == "richtap_file_open" else (0, 1, 4096, 0xffffffffffffffff)
        for value in values:
            before, after = run(old, name, value), run(new, name, value)
            if before != after:
                raise AssertionError(f"{name} differs for {value}")
            cases.append({"function": name, "input": value, "match": True, "result": after})
    result = {"stock_sha256": stock_sha, "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "cases": cases, "scope": "Isolated callbacks with simulated module reference services. No registration or hardware test."}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
