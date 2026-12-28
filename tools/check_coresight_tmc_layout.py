#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check compiled layout against offsets observed in the stock ARM64 code."""
import json
from pathlib import Path
import sys
from elftools.elf.elffile import ELFFile

EXPECTED = {
    "off_byte_cntr_enable": 0x90, "off_byte_cntr_read_active": 0x91,
    "off_byte_cntr_block_size": 0x98, "off_byte_cntr_irq_cnt": 0xa0,
    "off_byte_cntr_wq": 0xa8, "off_byte_cntr_byte_cntr_lock": 0x138,
    "off_byte_cntr_tmcdrvdata": 0x170, "off_byte_cntr_offset": 0x190,
    "off_byte_cntr_total_size": 0x1a0, "off_tmc_drvdata_size": 0x84,
    "off_tmc_drvdata_memwidth": 0x90, "off_etr_buf_size": 0x10,
    "off_etr_buf_ops": 0x30, "off_etr_buf_operations_get_data": 0x10,
    "sizeof_tmc_drvdata": 0x1b0,
}
with Path(sys.argv[1]).open("rb") as stream:
    elf = ELFFile(stream)
    assert elf["e_machine"] == "EM_AARCH64" and elf.little_endian
    table = elf.get_section_by_name(".symtab")
    actual = {}
    for name in EXPECTED:
        symbol, = table.get_symbol_by_name(name)
        data = elf.get_section(symbol["st_shndx"]).data()
        start = symbol["st_value"]
        actual[name] = int.from_bytes(data[start:start + 8], "little")
assert actual == EXPECTED, (actual, EXPECTED)
print(json.dumps({key: hex(value) for key, value in actual.items()}, indent=2))
