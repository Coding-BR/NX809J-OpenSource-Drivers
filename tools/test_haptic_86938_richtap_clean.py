#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare isolated NX809J and candidate RichTap buffer resets in ARM64 emulation."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CODE, SERVICE, DATA, STACK, STOP = 0x100000, 0x200000, 0x300000, 0x400000, 0x500000
NODES, STRIDE, PAYLOAD, LENGTH = 16, 0x500, 0x18, 1000
STOCK_SHA = "05e946134e27ef741fcbb67cdb2dcc93bf9a75f439fa341178459c3e8825187e"


def extract(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        symbols = elf.get_section_by_name(".symtab")
        sym = next(s for s in symbols.iter_symbols() if s.name == "richtap_clean_buf")
        section, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        code = bytearray(elf.get_section(section).data()[start:start + size])
        calls = 0
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != section:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                pos = rel["r_offset"] - start
                if not 0 <= pos < size:
                    continue
                if (rel["r_info_type"] != 283 or rel["r_addend"] or
                        table.get_symbol(rel["r_info_sym"]).name != "memset"):
                    raise ValueError("Unexpected relocation in reset function")
                word, = struct.unpack_from("<I", code, pos)
                delta = (SERVICE - (CODE + pos)) >> 2
                struct.pack_into("<I", code, pos, (word & 0xfc000000) | (delta & 0x3ffffff))
                calls += 1
        if not calls:
            raise ValueError("No memset calls found")
        return bytes(code)


def run(code, offset, initial, addresses):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for addr, size in ((CODE, 0x2000), (SERVICE, 0x1000), (DATA, 0x10000),
                       (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(addr, size)
    uc.mem_write(CODE, code)
    uc.mem_write(SERVICE, struct.pack("<I", 0xd65f03c0))
    uc.mem_write(DATA, bytes(initial))
    uc.mem_write(DATA + offset, struct.pack("<Q", addresses[0]))
    uc.reg_write(arm.UC_ARM64_REG_X0, DATA)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    calls = []

    def memset(machine, pc, size, context):
        dst = machine.reg_read(arm.UC_ARM64_REG_X0)
        value = machine.reg_read(arm.UC_ARM64_REG_X1) & 255
        length = machine.reg_read(arm.UC_ARM64_REG_X2)
        if dst not in [a + PAYLOAD for a in addresses] or value or length != LENGTH:
            raise AssertionError("Unexpected memset arguments")
        calls.append((dst, value, length))
        machine.mem_write(dst, bytes(length))
        machine.reg_write(arm.UC_ARM64_REG_X0, dst)

    uc.hook_add(UC_HOOK_CODE, memset, begin=SERVICE, end=SERVICE)
    uc.emu_start(CODE, STOP, count=10000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Reset did not return")
    return bytes(uc.mem_read(DATA + 0x2000, NODES * STRIDE)), calls


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--candidate-offset", type=lambda s: int(s, 0), required=True)
    a = p.parse_args()
    stock_sha = hashlib.sha256(a.stock.read_bytes()).hexdigest()
    if stock_sha != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    stock, candidate = extract(a.stock), extract(a.candidate)
    rows = []
    for seed in range(12):
        rng = random.Random(seed)
        addresses = [DATA + 0x2000 + i * STRIDE for i in range(NODES)]
        rng.shuffle(addresses)
        nodes = bytearray(rng.randbytes(NODES * STRIDE))
        for i, addr in enumerate(addresses):
            pos = addr - (DATA + 0x2000)
            struct.pack_into("<Q", nodes, pos + 8, addresses[(i + 1) % NODES])
        initial = bytearray(rng.randbytes(0x10000))
        initial[0x2000:0x2000 + len(nodes)] = nodes
        expected = bytearray(nodes)
        for addr in addresses:
            pos = addr - (DATA + 0x2000)
            expected[pos] = 255
            expected[pos + PAYLOAD:pos + PAYLOAD + LENGTH] = bytes(LENGTH)
        old, old_calls = run(stock, 0x610, initial, addresses)
        new, new_calls = run(candidate, a.candidate_offset, initial, addresses)
        ok = old == new == expected and old_calls == new_calls
        rows.append({"seed": seed, "match": ok, "memset_calls": len(new_calls)})
        if not ok:
            raise AssertionError("Buffer reset differs for seed " + str(seed))
    result = {"stock_sha256": stock_sha,
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "stock_start_buf_offset": "0x610", "candidate_start_buf_offset": hex(a.candidate_offset),
              "cases": rows, "scope": "Isolated buffer reset with simulated memset and valid linked buffers. No hardware, concurrency or ioctl validation."}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
