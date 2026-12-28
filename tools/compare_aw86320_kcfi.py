#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ARM64 KCFI tags for AW86320 indirect callbacks."""
import argparse
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile

CALLBACKS = (
    "irq_handle", "aw_i2c_probe", "aw_remove", "aw_shutdown", "aw_i2c_suspend",
    "aw_i2c_resume", "ram_load", "ram_work_routine", "aw86320_timecheck_work_handle",
    "get_ic_id", "enable_show", "enable_store", "speed_show", "speed_store",
    "freq_show", "freq_store", "reg_show", "reg_store", "ram_update_store",
    "duration_show", "duration_store", "init_module", "cleanup_module",
)


def inspect(path):
    tags = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64"
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            if sym.name in CALLBACKS and isinstance(sym["st_shndx"], int):
                offset = sym["st_value"]
                assert offset >= 4
                data = elf.get_section(sym["st_shndx"]).data()
                tags[sym.name] = f"0x{int.from_bytes(data[offset-4:offset], 'little'):08x}"
    assert set(tags) == set(CALLBACKS)
    return tags


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = inspect(args.stock), inspect(args.candidate)
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          stock=stock, candidate=candidate, match=stock == candidate), indent=2))
    if stock != candidate:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
