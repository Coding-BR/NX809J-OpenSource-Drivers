#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare emitted KCFI tags for named Nubia hardware version functions."""
import argparse
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile

CALLBACKS = (
    "charger_100W", "charger_80W", "cleanup_module", "debug_value_show", "debug_value_store",
    "hml_config_version_show", "init_module", "nubia_charge_version_show", "nubia_get_gpio_status",
    "nubia_get_hw_id", "nubia_get_hw_pcb_version", "nubia_get_pcb_table_item_by_gpio",
    "nubia_get_rf_band_by_gpio", "nubia_gpio_ctrl", "nubia_gpio_ctrl1",
    "nubia_hw_pcb_version_show", "nubia_hw_rf_band_show", "nubia_hw_ver_probe",
    "nubia_hw_ver_remove", "nubia_hw_version_init",
)


def inspect(path):
    tags = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64"
        symbols = list(elf.get_section_by_name(".symtab").iter_symbols())
        # A KCFI prefix is a data word immediately before an AArch64
        # function entry. A preceding instruction is not a type ID.
        mapping = {(s["st_shndx"], s["st_value"]): s.name[1]
                   for s in symbols if s.name.startswith(("$d.", "$x."))}
        for sym in symbols:
            if sym.name not in CALLBACKS or not isinstance(sym["st_shndx"], int):
                continue
            section, offset = sym["st_shndx"], sym["st_value"]
            if offset >= 4 and mapping.get((section, offset - 4)) == "d" and mapping.get((section, offset)) == "x":
                data = elf.get_section(section).data()
                tags[sym.name] = f"0x{int.from_bytes(data[offset-4:offset], 'little'):08x}"
            else:
                tags[sym.name] = None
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
                          stock=stock, candidate=candidate, match=stock == candidate,
                          matching_prefixes=sum(stock[n] is not None and stock[n] == candidate[n] for n in stock),
                          without_prefix=sorted(n for n in stock if stock[n] is None and candidate[n] is None)), indent=2))
    if stock != candidate:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
