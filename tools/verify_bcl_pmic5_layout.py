#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the local ARM64 BCL layouts used by the emulation."""
import argparse
import json
from pathlib import Path
from elftools.elf.elffile import ELFFile

EXPECTED = {
    "off_thermal_zone_device_devdata": 0x418, "off_thermal_zone_device_trips": 0x5a0,
    "off_thermal_trip_desc_trip": 0, "size_thermal_trip_desc": 0xe8,
    "off_bcl_peripheral_data_irq_num": 0, "off_bcl_peripheral_data_status_bit_idx": 4,
    "off_bcl_peripheral_data_last_val": 0x10, "off_bcl_peripheral_data_def_vbat_min_thresh": 0x14,
    "off_bcl_peripheral_data_state_trans_lock": 0x18, "off_bcl_peripheral_data_irq_enabled": 0x48,
    "off_bcl_peripheral_data_type": 0x4c, "off_bcl_peripheral_data_tz_dev": 0xa8,
    "off_bcl_peripheral_data_dev": 0xb0, "off_bcl_device_regmap": 8,
    "off_bcl_device_fg_bcl_addr": 0x10, "off_bcl_device_dig_major": 0x12, "off_bcl_device_no_bit_shift": 0x27,
    "off_bcl_device_ipc_log": 0x18, "off_bcl_device_param": 0x30, "off_bcl_device_desc": 0x760,
    "off_bcl_desc_vadc_type": 0, "off_bcl_desc_vbat_regs": 4, "off_bcl_desc_vbat_zone_enabled": 0x10,
    "off_bcl_desc_vcmp_thresh_base": 0x14, "off_bcl_desc_vcmp_thresh_max": 0x18,
    "off_task_struct_comm": 0x910, "size_bcl_peripheral_data": 0xb8,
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
