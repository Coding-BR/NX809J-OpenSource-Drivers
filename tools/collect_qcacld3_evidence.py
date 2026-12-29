#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Collect a read-only NX809J WLAN snapshot over root ADB."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess

PROBE = r'''
printf 'root_uid\t'; id -u
printf 'kernel\t'; uname -r
printf 'device\t'; getprop ro.product.device
printf 'build_type\t'; getprop ro.build.type
printf 'wlan_driver_status\t'; getprop wlan.driver.status
for m in qca_cld3_peach_v2 cnss2; do
    d=/sys/module/$m
    if [ -d "$d" ]; then
        for f in initstate refcnt taint version srcversion; do
            printf 'module.%s.%s\t' "$m" "$f"
            if [ -r "$d/$f" ]; then cat "$d/$f"; else echo; fi
        done
    fi
done
for f in operstate carrier; do
    printf 'wlan0.%s\t' "$f"
    if [ -r "/sys/class/net/wlan0/$f" ]; then cat "/sys/class/net/wlan0/$f" 2>/dev/null; else echo; fi
done
if [ -r /proc/config.gz ]; then
    zcat /proc/config.gz | grep -E '^(CONFIG_(ARM_SMMU|QCOM_IOMMU_UTIL|IPA3|IOMMU_API|MODVERSIONS)=|# CONFIG_(ARM_SMMU|QCOM_IOMMU_UTIL|IPA3) is not set)' | sed 's/^/config\t/'
fi
'''


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    r = subprocess.run([a.adb, "shell", "su -c 'sh -s'"], input=PROBE,
                       capture_output=True, text=True, check=True, timeout=30)
    data = {"collected_at_utc": datetime.now(timezone.utc).isoformat(),
            "access": "read-only root ADB", "config": []}
    for line in r.stdout.replace("\r", "").splitlines():
        key, value = line.split("\t", 1)
        if key == "config":
            data["config"].append(value)
        else:
            data[key] = value
    assert data.get("root_uid") == "0"
    a.output.write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
