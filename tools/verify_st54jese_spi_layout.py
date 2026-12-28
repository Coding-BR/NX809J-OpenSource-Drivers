#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the local kernel SPI layouts used by the ARM64 test harness."""
import argparse
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile

from test_st54jese_ioctl_emulation import COMMANDS

EXPECTED = {
    "off_device_driver_data": 0x98, "off_spi_device_cs_setup": 0x474,
    "off_spi_delay_unit": 2, "off_inode_i_rdev": 0x4c, "off_file_private_data": 0x20, "off_spi_device_dev": 0,
    "off_spi_device_mode": 0x3b0, "off_spi_device_bits_per_word": 0x3ac,
    "off_spi_device_max_speed_hz": 0x398,
    **{"cmd_" + name: value for name, value in COMMANDS.items()
       if name not in ("unknown", "bad_magic")},
    "off_spi_message_transfers": 0, "off_spi_message_actual_length": 0x34,
    "off_spi_transfer_tx_buf": 0, "off_spi_transfer_rx_buf": 8,
    "off_spi_transfer_len": 0x10, "off_spi_transfer_bits_per_word": 0x4a,
    "off_spi_transfer_delay": 0x4c, "off_spi_transfer_speed_hz": 0x58,
    "off_spi_transfer_transfer_list": 0x70, "size_transfer": 0x88, "size_message": 0x70,
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("object", type=Path)
    args = p.parse_args()
    with args.object.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64"
        table = elf.get_section_by_name(".symtab")
        found = {}
        for name in EXPECTED:
            sym, = table.get_symbol_by_name(name)
            data = elf.get_section(sym["st_shndx"]).data()
            found[name] = int.from_bytes(data[sym["st_value"]:sym["st_value"] + 8], "little")
    assert found == EXPECTED, (found, EXPECTED)
    print(json.dumps({name: hex(value) for name, value in found.items()}, indent=2))


if __name__ == "__main__":
    main()
