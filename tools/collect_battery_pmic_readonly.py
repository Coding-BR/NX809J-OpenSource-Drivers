#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read selected NX809J identity data over ADB; never change device state."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

from elftools.elf.elffile import ELFFile

MODULES = ("qti_battery_charger", "qti_pmic_glink", "zte_misc")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    p.add_argument("--stock-dir", type=Path, required=True)
    p.add_argument("--serial", help="Select a device locally; never included in the report")
    a = p.parse_args()
    adb = [a.adb] + (["-s", a.serial] if a.serial else [])

    def read(*args):
        return subprocess.check_output(adb + list(args), timeout=30, stderr=subprocess.PIPE)

    def shell(command):
        return read("shell", command).decode().strip()

    model = shell("getprop ro.product.model")
    if model != "NX809J":
        raise SystemExit("Unexpected device model")
    loaded = {}
    for line in shell("awk '{print $1, $2, $3, $5}' /proc/modules").splitlines():
        fields = line.split()
        if len(fields) == 4 and fields[0] in MODULES:
            loaded[fields[0]] = {"size": int(fields[1]), "refcount": int(fields[2]), "state": fields[3]}
    for name in MODULES:
        entry = loaded.setdefault(name, {"state": "not_observed"})
        note = read("exec-out", "cat", f"/sys/module/{name}/notes/.note.gnu.build-id") if name in loaded and entry["state"] != "not_observed" else b""
        with (a.stock_dir / (name + ".ko")).open("rb") as f:
            sec = ELFFile(f).get_section_by_name(".note.gnu.build-id")
            stock_note = sec.data() if sec else b""
        header = bytes.fromhex("040000001400000003000000474e5500")
        entry["live_build_id"] = note[16:].hex() if note.startswith(header) and len(note) == 36 else None
        entry["stock_build_id"] = stock_note[16:].hex() if stock_note.startswith(header) and len(stock_note) == 36 else None
        entry["matches_stock_build_id"] = bool(note) and note == stock_note
    btf = read("exec-out", "cat", "/sys/kernel/btf/vmlinux")
    config = read("exec-out", "cat", "/proc/config.gz")
    availability = {}
    for name in MODULES:
        availability[name] = shell(f"if [ -r /sys/kernel/btf/{name} ]; then echo available; else echo unavailable; fi")
    supplies = {}
    for name in ("battery", "usb", "wireless"):
        base = f"/sys/class/power_supply/{name}"
        if shell(f"if [ -d {base} ]; then echo yes; else echo no; fi") != "yes":
            supplies[name] = {"state": "not_observed"}
            continue
        values = {}
        for prop in ("type", "status", "health", "online", "present", "capacity"):
            if shell(f"if [ -r {base}/{prop} ]; then echo yes; else echo no; fi") == "yes":
                values[prop] = shell(f"cat {base}/{prop}")
        link = shell(f"if [ -e {base}/device/driver/module ]; then readlink -f {base}/device/driver/module; fi")
        values["driver_module"] = Path(link).name if link else None
        supplies[name] = values
    print(json.dumps({
        "captured_utc": datetime.now(timezone.utc).isoformat(),
        "read_only": True, "model": model, "kernel": shell("uname -r"),
        "build_type": shell("getprop ro.build.type"), "adb_uid": shell("id -u"),
        "modules": loaded, "module_btf": availability, "power_supplies": supplies,
        "vmlinux_btf_sha256": hashlib.sha256(btf).hexdigest(),
        "config_gz_sha256": hashlib.sha256(config).hexdigest(),
        "scope": "Build IDs identify the loaded build; they do not prove runtime equivalence."
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
