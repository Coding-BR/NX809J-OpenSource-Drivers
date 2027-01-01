#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Collect only PCIe's known provider labels from read-only NX809J kallsyms."""
import argparse
from datetime import datetime, timezone
import json
import subprocess

EXPECTED = {
    "qcom_clk_dump": "clk_qcom",
    "crm_dump_regs": "crm_v2",
    "crm_get_device": "crm_v2",
    "crm_read_curr_perf_ol": "crm_v2",
    "crm_write_perf_ol": "crm_v2",
    "crm_write_pwr_states": "crm_v2",
    "msm_gpio_mpm_wake_set": "pinctrl_msm",
    "pcie_pdc_cfg_irq": "pcie_pdc",
    "qcom_register_early_ssr_notifier": "rproc_qcom_common",
    "ipc_log_context_create": "qcom_ipc_logging",
    "ipc_log_context_destroy": "qcom_ipc_logging",
    "ipc_log_string": "qcom_ipc_logging",
}
PREFIXES = ("", "__ksymtab_", "__crc_")


def parse(lines):
    targets = {prefix + symbol: (symbol, prefix) for symbol in EXPECTED for prefix in PREFIXES}
    found = {}
    for line in lines:
        fields = line.split()
        if len(fields) < 3 or fields[2] not in targets:
            continue
        symbol, prefix = targets[fields[2]]
        provider = fields[3].strip("[]") if len(fields) > 3 else "builtin"
        key = (symbol, prefix)
        if key in found and found[key] != provider:
            raise ValueError("Conflicting provider for " + symbol)
        found[key] = provider
    for symbol, provider in EXPECTED.items():
        if any(found.get((symbol, prefix)) != provider for prefix in PREFIXES):
            raise ValueError("Missing or unexpected provider markers for " + symbol)
    return {symbol: {"provider": provider, "export_marker": True, "crc_marker": True}
            for symbol, provider in EXPECTED.items()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", required=True)
    a = p.parse_args()
    model = subprocess.check_output([a.adb, "shell", "getprop", "ro.product.device"], text=True).strip()
    if model != "NX809J":
        raise SystemExit("Expected NX809J")
    proc = subprocess.Popen([a.adb, "exec-out", "su", "-c", "cat /proc/kallsyms"],
                            stdout=subprocess.PIPE, text=True)
    try:
        symbols = parse(proc.stdout)
    finally:
        proc.stdout.close()
        status = proc.wait()
    if status:
        raise SystemExit("ADB read failed")
    print(json.dumps({"device": model, "source": "/proc/kallsyms", "device_writes": False,
                      "crc_values_verified_live": False, "symbols": symbols,
                      "recorded_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
