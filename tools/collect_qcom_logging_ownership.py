#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Record only logging symbol ownership from read-only NX809J kallsyms output."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess

SYMBOLS = ("ipc_log_context_create", "ipc_log_context_destroy", "ipc_log_string")
PREFIXES = ("", "__ksymtab_", "__crc_")


def parse_lines(lines):
    records = {}
    for line in lines.splitlines():
        fields = line.split()
        if len(fields) != 2:
            continue
        name, provider = fields
        if name in {prefix + symbol for prefix in PREFIXES for symbol in SYMBOLS}:
            if name in records and records[name] != provider:
                raise ValueError("Conflicting provider for " + name)
            records[name] = provider
    result = {}
    for symbol in SYMBOLS:
        providers = [records.get(prefix + symbol) for prefix in PREFIXES]
        if providers != ["[qcom_ipc_logging]"] * 3:
            raise ValueError("Missing or unexpected ownership markers for " + symbol)
        result[symbol] = {"provider": "qcom_ipc_logging", "export_marker": True, "crc_marker": True}
    return result


def load_ownership_evidence(path):
    evidence = json.loads(Path(path).read_text())
    expected = {symbol: {"provider": "qcom_ipc_logging", "export_marker": True, "crc_marker": True}
                for symbol in SYMBOLS}
    if (evidence.get("schema") != 1 or evidence.get("record_type") != "live_symbol_ownership"
            or evidence.get("device") != "NX809J" or evidence.get("source") != "/proc/kallsyms"
            or evidence.get("symbols") != expected or evidence.get("device_writes") is not False):
        raise ValueError("Invalid logging ownership evidence")
    return evidence


def main():
    p = argparse.ArgumentParser(description=__doc__)
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--adb", help="Path to adb for a read-only live collection")
    source.add_argument("--filtered", type=Path, help="Previously filtered name/provider lines")
    args = p.parse_args()
    if args.adb:
        model = subprocess.check_output([args.adb, "shell", "getprop", "ro.product.device"], text=True).strip()
        if model != "NX809J":
            raise SystemExit("Expected NX809J, received " + model)
        raw = subprocess.check_output([args.adb, "shell", "su -c 'cat /proc/kallsyms'"], text=True)
        lines = (" ".join(parts[2:4]) for line in raw.splitlines()
                 if len(parts := line.split()) >= 4)
        filtered = "\n".join(lines)
    else:
        filtered = args.filtered.read_text()
    result = {"schema": 1, "record_type": "live_symbol_ownership",
              "device": "NX809J", "source": "/proc/kallsyms",
              "recorded_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "collection_method": "read_only_adb" if args.adb else "filtered_live_output",
              "symbols": parse_lines(filtered), "crc_values_verified_live": False,
              "device_writes": False}
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
