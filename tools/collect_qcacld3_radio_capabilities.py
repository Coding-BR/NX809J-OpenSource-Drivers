#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Collect privacy-limited, read-only Wi-Fi capability evidence over ADB."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess


def collect(adb):
    def shell(*args):
        return subprocess.run([adb, "shell", *args], check=True, capture_output=True,
                              text=True, timeout=30).stdout.replace("\r", "")

    if shell("getprop", "ro.product.device").strip() != "NX809J":
        raise SystemExit("Expected an NX809J")
    info = shell("iw", "dev", "wlan0", "info")
    phy = re.search(r"^\s*wiphy (\d+)$", info, re.M)
    if not phy:
        raise SystemExit("Cannot identify wlan0 PHY")
    capabilities = shell("iw", "phy", "phy" + phy[1], "info")
    link = shell("iw", "dev", "wlan0", "link")
    power = shell("iw", "dev", "wlan0", "get", "power_save")
    bands = {}
    current = None
    modes = []
    in_modes = False
    for line in capabilities.splitlines():
        if match := re.match(r"\s*Band (\d+):", line):
            current = match[1]
            bands[current] = {"frequencies_mhz": [], "disabled": 0,
                              "radar_detection": 0, "he_modes": [], "eht_modes": []}
        if "Supported interface modes:" in line:
            in_modes = True
            continue
        if in_modes:
            match = re.match(r"\s*\* (.+)$", line)
            if match:
                modes.append(match[1].strip())
                continue
            in_modes = False
        if current is None:
            continue
        if match := re.match(r"\s*\* (\d+) MHz \[\d+\](.*)$", line):
            bands[current]["frequencies_mhz"].append(int(match[1]))
            bands[current]["disabled"] += int("disabled" in match[2])
            bands[current]["radar_detection"] += int("radar detection" in match[2])
        if match := re.match(r"\s*(HE|EHT) Iftypes:\s*(.+)$", line):
            bands[current][match[1].lower() + "_modes"].append(match[2].strip())
    channel = re.search(r"channel (\d+) \((\d+) MHz\), width: (\d+) MHz", info)
    frequency = re.search(r"^\s*freq: (\d+)$", link, re.M)
    rates = {}
    for direction in ("tx", "rx"):
        if match := re.search(r"^\s*" + direction + r" bitrate: ([0-9.]+) MBit/s", link, re.M):
            rates[direction + "_mbit_s"] = float(match[1])
    return {
        "collected_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "Read-only advertised PHY capabilities and current link",
        "kernel": shell("uname", "-r").strip(),
        "interface_modes": modes,
        "bands": bands,
        "current_link": {
            "connected": bool(frequency),
            "frequency_mhz": int(frequency[1]) if frequency else None,
            "channel": int(channel[1]) if channel else None,
            "width_mhz": int(channel[3]) if channel else None,
            "power_save": power.strip().removeprefix("Power save: "),
            **rates,
        },
        "limitations": "Advertised capabilities do not establish successful operation on each band. SSID and MAC addresses are omitted.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = json.dumps(collect(args.adb), indent=2) + "\n"
    if args.output:
        args.output.write_text(report)
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
