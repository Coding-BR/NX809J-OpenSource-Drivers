#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Measure APF initialization offsets in stock and candidate ARM64 code."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import arm64_const as arm

CODE, ADAPTER, STACK, STOP = 0x100000, 0x200000, 0x300000, 0x400000


def probe(path):
    with path.open("rb") as f:
        digest = file_digest(f, "sha256").hexdigest()
        f.seek(0)
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64 relocatable ELF")
        table = elf.get_section_by_name(".symtab")
        symbols = table.get_symbol_by_name("hdd_apf_context_init") or []
        if len(symbols) != 1:
            raise ValueError("Ambiguous APF initializer")
        sym = symbols[0]
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        body = bytearray(elf.get_section(idx).data()[start:start + size])
        calls = {}
        for sec in elf.iter_sections():
            if sec["sh_type"] != "SHT_RELA" or sec["sh_info"] != idx:
                continue
            for pos, info, add in struct.iter_unpack("<QQq", sec.data()):
                if start <= pos < start + size:
                    target = table.get_symbol(info >> 32).name
                    if info & 0xffffffff != 283 or target != "qdf_event_create" or add:
                        raise ValueError("Unexpected initializer relocation")
                    calls[pos - start] = target
        if len(calls) != 1:
            raise ValueError("Expected exactly one event initialization call")
        for offset in calls:
            struct.pack_into("<I", body, offset, 0xd503201f)  # NOP for the mocked call

    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for address, size in ((CODE, 0x1000), (ADAPTER, 0x20000), (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(address, size)
    uc.mem_write(CODE, bytes(body))
    events, writes = [], []

    def on_code(machine, pc, size, _):
        if pc - CODE in calls:
            events.append(machine.reg_read(arm.UC_ARM64_REG_X0) - ADAPTER)

    def on_write(machine, access, address, size, value, _):
        writes.append((address - ADAPTER, size, value))

    uc.hook_add(UC_HOOK_CODE, on_code)
    uc.hook_add(UC_HOOK_MEM_WRITE, on_write, begin=ADAPTER, end=ADAPTER + 0x1ffff)
    uc.reg_write(arm.UC_ARM64_REG_X0, ADAPTER)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.emu_start(CODE, STOP, count=1000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP or len(events) != 1:
        raise ValueError("Initializer did not complete as expected")
    event = events[0]
    return {"sha256": digest, "event_offset": event,
            "writes_relative_to_event": [{"offset": p - event, "size": n, "value": v}
                                         for p, n, v in writes]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = probe(a.stock), probe(a.candidate)
    print(json.dumps({
        "scope": "ARM64 APF initializer only. qdf_event_create is mocked. Offsets are relative to the adapter.",
        "stock": stock, "candidate": candidate,
        "relative_writes_match": stock["writes_relative_to_event"] == candidate["writes_relative_to_event"],
        "limitation": "Different private adapter offsets do not alone establish an external ABI mismatch.",
    }, indent=2))


if __name__ == "__main__":
    main()
