#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ARM64 KCFI type hashes at the pm_debug indirect entry points."""
import argparse
import json
from pathlib import Path
from elftools.elf.elffile import ELFFile

NAMES = (
    "can_glink_output", "can_qrtr_output", "param_set_aod_state",
    "param_set_forcetrigger_which", "param_set_time_nexttrigger",
    "param_set_trigger_wakepercent", "param_set_time_screen_off", "param_set_time_subsyswake",
    "param_set_sleep_zswscnoff_state", "notify_tcp_param_change",
    "pm_modem_sleep_time_show", "pm_modem_awake_time_show",
    "pm_modem_sleep_or_awake_show", "pm_modem_phys_link_time_show",
    "packet_v4_in_filter", "packet_v4_out_filter", "packet_v6_in_filter", "packet_v6_out_filter",
    "zte_pm_debug_probe", "zte_pm_debug_remove", "zte_pm_debug_suspend",
    "zte_pm_debug_resume", "clk_debug_suspend_trace_probe",
)


def inspect(path):
    result = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64" and elf.little_endian
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            if sym.name not in NAMES or not isinstance(sym["st_shndx"], int):
                continue
            pos = sym["st_value"]
            assert pos >= 4
            data = elf.get_section(sym["st_shndx"]).data()[pos - 4:pos]
            assert len(data) == 4
            result[sym.name] = data.hex()
    assert set(result) == set(NAMES)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = inspect(a.stock), inspect(a.candidate)
    differences = {n: {"stock": stock[n], "candidate": candidate[n]}
                   for n in NAMES if stock[n] != candidate[n]}
    print(json.dumps({"checked": len(NAMES), "matching": len(NAMES) - len(differences),
                      "differences": differences, "stock": stock, "candidate": candidate}, indent=2))
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
