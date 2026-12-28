#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the 23 independently identified Goodix KCFI preambles."""
import argparse
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile

CALLBACKS = (
    "gf_ioctl", "gf_compat_ioctl", "gf_open", "gf_release", "gf_irq", "gf_probe",
    "gf_remove", "goodixfp_init_drm_notifier", "goodix_fb_state_chg_callback",
    "sendnlmsg", "netlink_init", "nl_data_ready", "netlink_exit",
    "zte_goodix_pinctrl_init", "zte_goodix_pinctrl_select", "gf_parse_dts",
    "gf_cleanup", "gf_power_on", "gf_power_off", "gf_hw_reset", "gf_irq_num",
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
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = inspect(args.stock), inspect(args.candidate)
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "stock": stock, "candidate": candidate, "match": stock == candidate}, indent=2))
    if stock != candidate:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
