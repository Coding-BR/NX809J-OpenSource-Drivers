#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify ARM64 structure offsets used by the BAM DMA emulation."""
import argparse
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile

EXPECTED = {
    "off_bam_chan_vc": 0, "off_bam_chan_bdev": 0x100, "off_bam_chan_id": 0x108,
    "off_bam_chan_slave": 0x110, "off_bam_chan_paused": 0x170, "off_bam_chan_reconfigure": 0x174,
    "off_virt_dma_chan_chan": 0, "off_virt_dma_chan_lock": 0xa0, "off_virt_dma_chan_desc_issued": 0xc8,
    "off_bam_device_regs": 0, "off_bam_device_dev": 8, "off_bam_device_ee": 0x1a8,
    "off_bam_device_layout": 0x1b8, "off_bam_device_ipc_log_dma": 0x218,
    "off_device_power": 0x108, "off_dev_pm_info_usage_count": 0xd8, "off_dev_pm_info_last_busy": 0x100,
    "size_dma_slave_config": 0x48, "size_reg_offset_data": 0x10, "index_bam_p_halt": 0xf,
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
