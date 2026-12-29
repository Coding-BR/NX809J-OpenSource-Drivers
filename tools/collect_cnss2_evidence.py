#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Collect a read-only CNSS2 and Wi-Fi snapshot through ADB and root."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess

PROBE = r'''
printf 'root_uid\t'; id -u
printf 'kernel\t'; uname -r
printf 'build_type\t'; getprop ro.build.type
printf 'device\t'; getprop ro.product.device
printf 'slot\t'; getprop ro.boot.slot_suffix
printf 'wlan_driver_status\t'; getprop wlan.driver.status
for m in cnss2 qca_cld3_peach_v2 cnss_utils cnss_prealloc cnss_plat_ipc_qmi_svc mhi pci_msm_drv wlan_firmware_service qmi_helpers; do
    d=/sys/module/$m
    [ -d "$d" ] || continue
    printf 'module\t%s\t' "$m"
    for field in initstate refcnt taint version srcversion; do
        if [ -r "$d/$field" ]; then v=$(cat "$d/$field"); else v=; fi
        printf '%s=%s\t' "$field" "$v"
    done
    printf 'holders='
    for holder in "$d"/holders/*; do
        [ -e "$holder" ] && printf '%s,' "${holder##*/}"
    done
    printf '\n'
done
for iface in /sys/class/net/wlan*; do
    [ -d "$iface" ] || continue
    printf 'interface\t%s\t' "${iface##*/}"
    for field in operstate carrier; do
        if [ -r "$iface/$field" ]; then v=$(cat "$iface/$field" 2>/dev/null); else v=; fi
        printf '%s=%s\t' "$field" "$v"
    done
    printf '\n'
done
'''


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    result = subprocess.run([args.adb, "shell", "su -c 'sh -s'"], input=PROBE,
                            text=True, capture_output=True, timeout=30, check=True)
    data = {"collected_at_utc": datetime.now(timezone.utc).isoformat(),
            "access": "read-only ADB shell with root", "modules": {}, "interfaces": {}}
    for line in result.stdout.replace("\r", "").splitlines():
        fields = line.split("\t")
        if fields[0] in ("module", "interface") and len(fields) >= 3:
            values = dict(item.split("=", 1) for item in fields[2:] if "=" in item)
            if "holders" in values:
                values["holders"] = sorted(filter(None, values["holders"].split(",")))
            data[fields[0] + "s"][fields[1]] = values
        elif len(fields) == 2:
            data[fields[0]] = fields[1]
        else:
            raise ValueError("Unexpected ADB response")
    if data.get("root_uid") != "0":
        raise RuntimeError("Root access was not available")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
