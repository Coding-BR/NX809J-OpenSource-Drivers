#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the compiled offsets used by BAM descriptor emulation."""
import argparse
import json
from pathlib import Path
from elftools.elf.elffile import ELFFile
from verify_bam_dma_layout import EXPECTED as BASE

EXTRA = {
    "off_bam_chan_fifo_virt": 0x158,
    "off_bam_chan_fifo_phys": 0x160,
    "off_bam_chan_head": 0x168,
    "off_bam_chan_tail": 0x16a,
    "off_bam_chan_initialized": 0x16c,
    "off_bam_chan_desc_list": 0x178,
    "off_bam_device_controlled_remotely": 0x1ac,
    "off_bam_device_powered_remotely": 0x1ad,
    "off_bam_device_active_channels": 0x1b0,
    "off_bam_device_r_mem": 0x1f8,
    "off_remote_mem_r_res": 0x0,
    "off_remote_mem_r_vbase": 0x8,
    "off_remote_mem_r_vsbase": 0x10,
    "off_remote_mem_r_pbase": 0x18,
    "off_remote_mem_is_r_mem": 0x1c,
    "off_virt_dma_desc_tx": 0x0,
    "off_virt_dma_desc_node": 0x98,
    "off_bam_async_desc_vd": 0x0,
    "off_bam_async_desc_num_desc": 0xa8,
    "off_bam_async_desc_xfer_len": 0xac,
    "off_bam_async_desc_flags": 0xb0,
    "off_bam_async_desc_curr_desc": 0xb8,
    "off_bam_async_desc_desc_node": 0xc0,
    "off_bam_async_desc_dir": 0xd0,
    "off_bam_async_desc_desc": 0xe0,
    "off_dma_async_tx_descriptor_callback": 0x28,
    "off_dma_async_tx_descriptor_callback_result": 0x30,
    "size_bam_desc_hw": 0x8,
    "size_bam_async_desc": 0xe0,
    "max_desc_normal": 0xfff,
    "max_desc_remote": 0x1f,
    "off_virt_dma_chan_desc_allocated": 0xa8,
    "off_virt_dma_chan_desc_submitted": 0xb8,
    "off_virt_dma_chan_desc_completed": 0xd8,
    "off_virt_dma_chan_desc_terminated": 0xe8,
    "off_dma_async_tx_descriptor_flags": 0x4,
    "off_dma_slave_config_src_maxburst": 0x20,
    "off_dma_slave_config_dst_maxburst": 0x24,
    "off_resource_start": 0x0,
}

def verify(path):
    expected = dict(BASE, **EXTRA)
    with Path(path).open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64":
            raise ValueError("Expected ARM64 layout object")
        table = elf.get_section_by_name(".symtab")
        found = {}
        for name in expected:
            sym, = table.get_symbol_by_name(name)
            data = elf.get_section(sym["st_shndx"]).data()
            pos = sym["st_value"]
            found[name] = int.from_bytes(data[pos:pos+8], "little")
        if found != expected:
            raise ValueError("Layout differs: " + str(found))
    return found

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("object", type=Path)
    print(json.dumps({k: hex(v) for k,v in verify(p.parse_args().object).items()}, indent=2))
