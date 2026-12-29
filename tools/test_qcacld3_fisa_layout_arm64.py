#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Measure FISA configuration writes in two ARM64 modules."""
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


def probe(path):
    with path.open("rb") as f:
        digest = file_digest(f, "sha256").hexdigest()
        f.seek(0)
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64 relocatable ELF")
        table = elf.get_section_by_name(".symtab")
        syms = table.get_symbol_by_name("dp_fisa_cfg_init") or []
        if len(syms) != 1:
            raise ValueError("Ambiguous FISA initializer")
        sym = syms[0]
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        if size > 0x800:
            raise ValueError("Unexpected initializer size")
        body = bytearray(elf.get_section(idx).data()[start:start + size])
        calls = []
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
                calls.append(offset)
        if len(calls) != 3:
            raise ValueError("Expected three configuration reads")

    results = {}
    for name, first, second in (("off", 0, 0), ("first", 1, 0),
                                ("second", 0, 1), ("on", 1, 1)):
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        for addr, length in ((CODE, 0x1000), (CONFIG, 0x1000), (VALUES, 0x2000),
                             (STACK, 0x4000), (STOP, 0x1000)):
            uc.mem_map(addr, length)
        uc.mem_write(CODE, bytes(body))
        uc.mem_write(VALUES + 0x1088, bytes([first, second]))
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
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP or len(reads) != 3:
            raise ValueError("Initializer did not complete")
        results[name] = writes
    return {"sha256": digest, "writes": results}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--candidate-layout", choices=("current", "stock"), default="current")
    a = p.parse_args()
    stock, candidate = probe(a.stock), probe(a.candidate)
    # The MiCode 137C header identifies the stock-shaped fields. The current
    # OnePlus layout has a different set of fields.
    layouts = {"stock": {184: "fisa_enable", 194: "rx_fisa", 195: "lru"},
               "candidate": {190: "rx_fisa", 192: "lru", 191: "aggr"}}
    if a.candidate_layout == "stock":
        layouts["candidate"] = layouts["stock"]
    values = {}
    for label, probe_result in (("stock", stock), ("candidate", candidate)):
        values[label] = {}
        for case, writes in probe_result["writes"].items():
            layout = layouts[label]
            values[label][case] = ({layout[w["offset"]]: w["value"] for w in writes}
                                   if len(writes) == len(layout) and
                                   {w["offset"] for w in writes} == set(layout) else None)
    logical_values_match = (all(v is not None for v in values["stock"].values()) and
                            values["stock"] == values["candidate"])
    input_mapping = ({"fisa_enable": "fisa_enable", "rx_fisa": "rx_fisa", "lru": "lru"}
                     if a.candidate_layout == "stock" else
                     {"fisa_enable": "rx_fisa", "rx_fisa": "aggr", "lru": "lru"})
    input_values_match = all(
        all(values["stock"][case][key] == values["candidate"][case][other]
            for key, other in input_mapping.items())
        for case in stock["writes"]
        if values["stock"][case] is not None and values["candidate"][case] is not None)
    input_values_match = input_values_match and all(
        values[label][case] is not None for label in values for case in stock["writes"])
    print(json.dumps({"scope": "Only dp_fisa_cfg_init writes are measured. Configuration reads are mocked. Offsets alone do not prove an external ABI mismatch.",
                      "candidate_layout": a.candidate_layout,
                      "stock": stock, "candidate": candidate,
                      "writes_match": stock["writes"] == candidate["writes"],
                      "inferred_field_values": values,
                      "input_value_pattern_match": input_values_match,
                      "inferred_field_values_match": logical_values_match}, indent=2))


if __name__ == "__main__":
    main()
