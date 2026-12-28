#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare emitted KCFI tags for named Nubia GPIO key callbacks."""
import argparse
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile

CALLBACKS = (
    "gpio_keys_probe", "gpio_keys_open", "gpio_keys_close", "gpio_keys_gpio_work_func",
    "gpio_keys_gpio_isr", "gpio_keys_irq_timer", "gpio_keys_irq_isr",
    "gpio_keys_quiesce_key", "gpio_keys_shutdown", "gpio_keys_suspend",
    "gpio_keys_resume", "gpio_keys_show_keys", "gpio_keys_show_switches",
    "gpio_keys_show_disabled_keys", "gpio_keys_store_disabled_keys",
    "gpio_keys_show_disabled_switches", "gpio_keys_store_disabled_switches",
    "gpio_keys_show_GamekeyStatus", "gpio_keys_store_GamekeyStatus",
    "init_module", "cleanup_module",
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
