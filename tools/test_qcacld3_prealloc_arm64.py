#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Emulate DP preallocation retries with mocked allocation results."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CODE, STACK, STOP, PSOC = 0x100000, 0x200000, 0x300000, 0x400000
ALLOC, TRACE = CODE + 0x800, CODE + 0x810


def probe(path):
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
        stream.seek(0)
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64 relocatable ELF")
        table = elf.get_section_by_name(".symtab")
        syms = table.get_symbol_by_name("ucfg_dp_prealloc_init") or []
        if len(syms) != 1:
            raise ValueError("Ambiguous preallocation initializer")
        sym = syms[0]
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        if size > 0x800:
            raise ValueError("Unexpected initializer size")
        body = bytearray(elf.get_section(idx).data()[start:start + size])
        for sec in elf.iter_sections():
            if sec["sh_type"] != "SHT_RELA" or sec["sh_info"] != idx:
                continue
            for pos, info, add in struct.iter_unpack("<QQq", sec.data()):
                if not start <= pos < start + size:
                    continue
                kind = info & 0xffffffff
                if kind == 283:
                    target = table.get_symbol(info >> 32).name
                    stub = {"dp_prealloc_init": ALLOC, "qdf_trace_msg": TRACE}.get(target)
                    if stub is None or add:
                        raise ValueError("Unexpected call " + target)
                    off = pos - start
                    struct.pack_into("<I", body, off, 0x94000000 | (((stub - CODE - off) >> 2) & 0x3ffffff))
                elif kind not in (275, 277):
                    raise ValueError("Unexpected relocation")

    cases = {}
    sequences = ((0,), (2, 0), (16, 0), (2, 3, 0), (2, 2, 2, 0), (2, 2, 2, 2))
    for sequence in sequences:
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        for addr, length in ((CODE, 0x1000), (STACK, 0x4000), (STOP, 0x1000)):
            uc.mem_map(addr, length)
        uc.mem_write(CODE, bytes(body))
        calls, traces = [], []

        def on_code(machine, pc, _size, _):
            if pc == ALLOC:
                calls.append(machine.reg_read(arm.UC_ARM64_REG_X0) == PSOC)
                if len(calls) > len(sequence):
                    raise ValueError("Unexpected additional allocation attempt")
                value = sequence[len(calls) - 1]
            elif pc == TRACE:
                traces.append({"level": machine.reg_read(arm.UC_ARM64_REG_X1),
                               "attempt": machine.reg_read(arm.UC_ARM64_REG_X4)})
                value = 0
            else:
                return
            machine.reg_write(arm.UC_ARM64_REG_X0, value)
            machine.reg_write(arm.UC_ARM64_REG_PC, machine.reg_read(arm.UC_ARM64_REG_X30))

        uc.hook_add(UC_HOOK_CODE, on_code)
        uc.reg_write(arm.UC_ARM64_REG_X0, PSOC)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(CODE, STOP, count=2000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Initializer did not return")
        cases[",".join(map(str, sequence))] = {
            "allocation_calls": calls, "traces": traces,
            "status": uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff}
    return {"sha256": digest, "cases": cases}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--candidate", required=True, type=Path)
    args = p.parse_args()
    stock, candidate = probe(args.stock), probe(args.candidate)
    mismatches = [k for k in stock["cases"] if stock["cases"][k] != candidate["cases"][k]]
    print(json.dumps({"scope": "Only retry control flow, status and trace levels/attempts with mocked calls.",
                      "stock": stock, "candidate": candidate, "mismatching_cases": mismatches}, indent=2))


if __name__ == "__main__":
    main()
