#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Collect a read-only NX809J WLAN snapshot over root ADB."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import struct
import subprocess

PROBE = r'''
printf 'root_uid\t'; id -u
printf 'kernel\t'; uname -r
printf 'device\t'; getprop ro.product.device
printf 'build_type\t'; getprop ro.build.type
printf 'wlan_driver_status\t'; getprop wlan.driver.status
printf 'firmware_class_path\t'; cat /sys/module/firmware_class/parameters/path 2>/dev/null; echo
ko=/vendor_dlkm/lib/modules/qca_cld3_peach_v2.ko
note=/sys/module/qca_cld3_peach_v2/notes/.note.gnu.build-id
if [ -r "$ko" ]; then
    printf 'on_disk_sha256\t'; sha256sum "$ko" | cut -d' ' -f1
fi
if [ -r "$note" ]; then
    printf 'live_note\t'; od -An -v -tx1 "$note" | tr -d ' \n'; echo
fi
# Record standard paths and format checks only; never export MAC contents.
dir=/vendor/firmware/wlan/qca_cld/peach_v2
for file in WCNSS_qcom_cfg.ini wifimac.dat wlan_mac.bin; do
    printf 'readable.%s\t' "$file"
    if [ -r "$dir/$file" ]; then echo yes; else echo no; fi
done
if [ -e "$dir/wifimac.dat" ] || [ -L "$dir/wifimac.dat" ]; then
    printf 'wifimac_target\t'; readlink -f "$dir/wifimac.dat"
fi
if [ -r "$dir/wifimac.dat" ]; then
    printf 'wifimac_format\t'
    if grep -Eq '^wifiaddr:([[:space:]]*0x[[:xdigit:]]{2}){6}[[:space:]]*$' "$dir/wifimac.dat"; then
        echo six_hex_octets
    else
        echo other
    fi
fi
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
    zcat /proc/config.gz | grep -E '^(CONFIG_(ARM_SMMU|QCOM_IOMMU_UTIL|IPA3|IOMMU_API|MODVERSIONS|SCHED_WALT|QCOM_RPROC_COMMON|QCOM_MINIDUMP|QCOM_VA_MINIDUMP)=|# CONFIG_(ARM_SMMU|QCOM_IOMMU_UTIL|IPA3|SCHED_WALT|QCOM_RPROC_COMMON|QCOM_MINIDUMP|QCOM_VA_MINIDUMP) is not set)' | sed 's/^/config\t/'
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
    if data.get("root_uid") != "0" or data.get("device") != "NX809J":
        raise ValueError("Expected NX809J and root access")
    if "on_disk_sha256" in data and not re.fullmatch(r"[0-9a-f]{64}", data["on_disk_sha256"]):
        raise ValueError("Invalid on-disk digest")
    if "live_note" in data:
        note = bytes.fromhex(data.pop("live_note"))
        if len(note) < 16 or note[12:16] != b"GNU\0" or struct.unpack_from("<III", note) != (4, len(note)-16, 3):
            raise ValueError("Unexpected GNU build ID note")
        data["live_build_id"] = note[16:].hex()
    a.output.write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
