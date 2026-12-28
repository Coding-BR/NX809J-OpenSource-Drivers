#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare emitted KCFI tags for named PM8941 power-key functions."""
import argparse
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile

CALLBACKS = (
    "cleanup_module", "init_module", "pm8941_pwrkey_freeze", "pm8941_pwrkey_hw_init",
    "pm8941_pwrkey_irq", "pm8941_pwrkey_probe", "pm8941_pwrkey_remove",
    "pm8941_pwrkey_restore", "pm8941_pwrkey_resume", "pm8941_pwrkey_suspend",
    "pm8941_reboot_notify", "pwrkey_poweroff", "pwrkey_timer", "vendor_mod_ponreg",
    "zte_set_timer",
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
