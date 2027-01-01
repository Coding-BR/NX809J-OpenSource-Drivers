#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Collect a read-only zte_tpd identity and binding snapshot from an NX809J."""
import argparse
import datetime
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    p.add_argument("--output", type=Path)
    a = p.parse_args()

    def shell(command):
        return subprocess.check_output([a.adb, "shell", command], text=True).strip()

    model = shell("getprop ro.product.model")
    if model != "NX809J" or shell("getprop sys.boot_completed") != "1":
        raise SystemExit("An NX809J with completed boot is required")
    ref = json.loads((ROOT / "references/nx809j-zte-tpd/device.json").read_text())
    line = shell("grep '^zte_tpd ' /proc/modules || true").split()
    state = line[4] if len(line) >= 5 else "not_listed"
    note = subprocess.run([a.adb, "exec-out", "cat",
                           "/sys/module/zte_tpd/notes/.note.gnu.build-id"], capture_output=True)
    raw = note.stdout
    build_id = raw[16:].hex() if note.returncode == 0 and raw[:16].hex() == "040000001400000003000000474e5500" else None
    digest = shell("sha256sum /vendor_dlkm/lib/modules/zte_tpd.ko 2>/dev/null || true").split()
    file_hash = digest[0] if digest and re.fullmatch("[0-9a-f]{64}", digest[0]) else None
    binding = shell("readlink /sys/bus/spi/drivers/synaptics_tcm_spi/module 2>/dev/null || true")
    names = shell('for f in /sys/class/input/input*/name; do '
                  'if [ -r "$f" ]; then n=$(cat "$f"); '
                  'if [ "$n" = synaptics_tcm_touch ]; then echo "$n"; fi; fi; done').splitlines()
    report = {
        "collected_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "model": model, "kernel": shell("uname -r"), "build_type": shell("getprop ro.build.type"),
        "slot": shell("getprop ro.boot.slot_suffix"), "shell_uid": shell("id -u"),
        "module_state": state, "running_build_id": build_id,
        "installed_sha256": file_hash,
        "running_id_matches_stock": build_id == ref["running_build_id"] if build_id else None,
        "file_matches_stock": file_hash == ref["installed_sha256"] if file_hash else None,
        "spi_driver_module": "zte_tpd" if binding.endswith("/zte_tpd") else None,
        "touch_input_registered": bool(names),
        "running_identity": "stock" if build_id == ref["running_build_id"] else "unverified",
        "physical_touch_tested": False, "device_modified": False,
        "scope": "Read-only identity and binding. File hash and build ID do not prove complete functionality."
    }
    text = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if a.output:
        a.output.write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
