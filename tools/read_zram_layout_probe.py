#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Extract the ARM64 Kbuild offsetof probe into a reproducible JSON layout."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile

FIELDS = """bd_device bd_disk private_data fops init_lock disksize backing_dev disk bdev
bitmap nr_pages f_mapping host i_mode i_size sizeof_zram page_shift qpace comp_algs
sizeof_limits logical_block_size physical_block_size io_min io_opt max_hw_discard_sectors
max_write_zeroes_sectors features major first_minor minors flags disk_name""".split()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--object", type=Path, required=True)
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    with a.object.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise SystemExit("Expected little-endian ARM64 object")
        symbol = elf.get_section_by_name(".symtab").get_symbol_by_name("zram_layout")[0]
        section = elf.get_section(symbol["st_shndx"])
        start, size = symbol["st_value"], symbol["st_size"]
        if size != 8 * len(FIELDS):
            raise SystemExit("Unexpected layout probe size")
        values = struct.unpack("<" + "Q" * len(FIELDS), section.data()[start:start + size])
    report = {
        "description": "ARM64 Kbuild offsetof probe; CONFIG_ZRAM_WRITEBACK=1 and CONFIG_QTI_PAGE_COMPRESSION_ENGINE=1",
        "kernel_config_sha256": hashlib.sha256(a.config.read_bytes()).hexdigest(),
        "values": dict(zip(FIELDS, values, strict=True)),
    }
    a.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
