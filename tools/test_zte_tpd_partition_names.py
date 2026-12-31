#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare partition-name strings, resolving the ELF pointer table in emulation."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from test_zte_tpd_static_config import StaticConfig
from test_zte_tpd_buffer_copy import arm, CODE, STR, ROD, STACK, STOP


class PartitionNames(StaticConfig):
    def __init__(self, path, symbol):
        super().__init__(path, symbol)
        bases = {".text": CODE, ".rodata": ROD, ".rodata.str1.1": STR}
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            rodata = elf.get_section_index(".rodata")
            if rodata is None:
                return
            for section in elf.iter_sections():
                if section["sh_type"] != "SHT_RELA" or section["sh_info"] != rodata:
                    continue
                table = elf.get_section(section["sh_link"])
                for rel in section.iter_relocations():
                    if rel["r_info_type"] != 257:
                        continue
                    target = table.get_symbol(rel["r_info_sym"])
                    idx = target["st_shndx"]
                    if not isinstance(idx, int):
                        continue
                    base = bases.get(elf.get_section(idx).name)
                    if base is not None:
                        addr = base + target["st_value"] + rel["r_addend"]
                        self.uc.mem_write(ROD + rel["r_offset"], struct.pack("<Q", addr))

    def run_name(self, value):
        uc = self.uc
        for reg, val in ((arm.UC_ARM64_REG_X0, value & 0xffffffff),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Partition lookup did not return")
        address = uc.reg_read(arm.UC_ARM64_REG_X0)
        data = bytearray()
        for i in range(64):
            byte = bytes(uc.mem_read(address + i, 1))[0]
            if not byte:
                return data.decode("ascii")
            data.append(byte)
        raise ValueError("Unterminated partition name")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = [PartitionNames(path, "syna_tcm_get_partition_id_string") for path in (a.stock, a.candidate)]
    cases = [*range(-2, 28), 0x7fffffff, 0x80000000, 0xffffffff]
    failures = []
    for value in cases:
        x, y = old.run_name(value), new.run_name(value)
        if x != y:
            failures.append(dict(value=value, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=len(cases), passed=len(cases)-len(failures), match=not failures,
                          failures=failures, device_access=False,
                          scope="Partition ID strings and invalid ID fallback"), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
