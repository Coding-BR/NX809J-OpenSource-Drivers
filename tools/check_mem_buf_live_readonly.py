#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare live module notes and partition hashes to local backups, read only."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

from elftools.elf.elffile import ELFFile


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("adb", "stock-dir", "backup-dir"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()

    def adb(*command):
        return subprocess.check_output([str(args.adb), *command])

    def root_read(command):
        return adb("exec-out", "su -c '" + command + "'")

    if adb("get-state").strip() != b"device":
        raise SystemExit("ADB device unavailable")
    properties = adb("shell", "getprop ro.product.model; getprop sys.boot_completed; "
                     "getprop ro.boot.slot_suffix; uname -r").decode().splitlines()
    if len(properties) != 4 or properties[0] != "NX809J":
        raise SystemExit("Unexpected device")
    modules = {}
    for name in ("mem_buf", "mem_buf_dev", "mem_buf_msgq"):
        with (args.stock_dir / (name + ".ko")).open("rb") as stream:
            note = ELFFile(stream).get_section_by_name(".note.gnu.build-id").data()
        live = root_read("cat /sys/module/" + name + "/notes/.note.gnu.build-id")
        modules[name] = {"build_id_note_matches_stock": live == note and bool(live)}
    backups = {}
    for name in ("vendor_boot_a", "vbmeta_a"):
        device_path = "/dev/block/by-name/" + name
        live_hash = root_read("sha256sum " + device_path).decode().split()[0]
        live_size = int(root_read("blockdev --getsize64 " + device_path).strip())
        backup = args.backup_dir / (name + ".img")
        backups[name] = {"bytes": backup.stat().st_size, "sha256": digest(backup),
                         "size_matches_device": backup.stat().st_size == live_size}
        backups[name]["sha256_matches_device"] = backups[name]["sha256"] == live_hash
    result = {"utc": datetime.now(timezone.utc).isoformat(), "read_only": True,
              "model": properties[0], "boot_completed": properties[1],
              "slot": properties[2], "kernel": properties[3], "modules": modules,
              "backups": backups, "twrp_access_verified": False, "device_test": False}
    print(json.dumps(result, indent=2))
    if (properties[1:3] != ["1", "_a"] or not all(x["build_id_note_matches_stock"] for x in modules.values())
            or not all(x["size_matches_device"] and x["sha256_matches_device"] for x in backups.values())):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
