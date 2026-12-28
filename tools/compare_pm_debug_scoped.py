#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Report raw function bytes for the selected PM debug reconstruction."""
import argparse
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile

NAMES = ("can_glink_output", "can_qrtr_output", "get_uid_from_state", "skb_header_pointer",
         "param_set_aod_state", "param_set_forcetrigger_which", "param_set_time_nexttrigger",
         "param_set_trigger_wakepercent", "param_set_time_screen_off", "param_set_time_subsyswake",
         "zte_pm_debug_probe", "zte_pm_debug_remove", "zte_pm_debug_suspend", "zte_pm_debug_resume",
         "packet_v4_in_filter", "packet_v4_out_filter", "packet_v6_in_filter", "packet_v6_out_filter",
         "pm_modem_sleep_time_show", "pm_modem_awake_time_show", "pm_modem_sleep_or_awake_show",
         "pm_modem_phys_link_time_show", "clk_debug_suspend_trace_probe", "can_print_packet",
         "zsw_pm_record_suspend_stats", "zsw_pm_record_resume_stats",
         "pm_subsystems_resume_suspend", "pm_subsystems_init", "param_set_sleep_zswscnoff_state",
         "zsw_pm_resume_calculate_wakepercent", "notify_tcp_param_change",
         "zte_pm_debug_vendor_init", "init_module", "cleanup_module",
         "record_sleep_awake_time_vendor", "packet_v4_filter", "packet_v6_filter")


def inspect(path):
    result = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64" and elf.little_endian
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            if sym.name not in NAMES or not isinstance(sym["st_shndx"], int):
                continue
            section = elf.get_section(sym["st_shndx"])
            offset, size = sym["st_value"], sym["st_size"]
            data = section.data()[offset:offset + size]
            assert size and len(data) == size and sym.name not in result
            result[sym.name] = {"size": size, "sha256": hashlib.sha256(data).hexdigest()}
    assert set(result) == set(NAMES)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = inspect(a.stock), inspect(a.candidate)
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "scope": "37 function symbols only, raw bytes before relocation",
                      "raw_identical": [n for n in NAMES if stock[n] == candidate[n]],
                      "stock": stock, "candidate": candidate,
                      "loadability_verified": False,
                      "candidate_is_linked_module": a.candidate.suffix == ".ko"}, indent=2))


if __name__ == "__main__":
    main()
