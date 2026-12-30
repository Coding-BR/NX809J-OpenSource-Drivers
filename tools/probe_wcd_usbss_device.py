#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only identity, binding and partition checks for WCD USBSS."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess

from elftools.elf.elffile import ELFFile


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", type=Path, required=True)
    p.add_argument("--module", type=Path, required=True, help="Expected local module file")
    p.add_argument("--vendor-sha256", required=True)
    p.add_argument("--vbmeta-sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    script = r"""
printf 'model=%s\n' "$(getprop ro.product.model)"
printf 'slot=%s\n' "$(getprop ro.boot.slot_suffix)"
printf 'boot=%s\n' "$(getprop sys.boot_completed)"
printf 'selinux=%s\n' "$(getenforce)"
printf 'state=%s\n' "$(cat /sys/module/wcd_usbss_i2c/initstate)"
printf 'binding=%s\n' "$(readlink /sys/bus/i2c/drivers/wcd-usbss-i2c-driver/3-000e)"
printf 'driver_module=%s\n' "$(readlink /sys/bus/i2c/drivers/wcd-usbss-i2c-driver/module)"
printf 'module=%s\n' "$(sha256sum /vendor_dlkm/lib/modules/wcd_usbss_i2c.ko | cut -d' ' -f1)"
printf 'vendor=%s\n' "$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d' ' -f1)"
printf 'vbmeta=%s\n' "$(sha256sum /dev/block/by-name/vbmeta_a | cut -d' ' -f1)"
"""
    def adb(*args):
        return subprocess.check_output([str(a.adb), *args], timeout=90)
    raw = adb("shell", "su -c 'sh -s' <<'WCD_EOF'\n" + script + "\nWCD_EOF")
    v = dict(line.split("=", 1) for line in raw.decode().replace("\r", "").splitlines()
             if "=" in line)
    note = adb("exec-out", "su -c 'cat /sys/module/wcd_usbss_i2c/notes/.note.gnu.build-id'")
    with a.module.open("rb") as f:
        expected_note = ELFFile(f).get_section_by_name(".note.gnu.build-id").data()
    checks = {
        "model": v.get("model") == "NX809J", "slot": v.get("slot") == "_a",
        "boot": v.get("boot") == "1", "selinux": v.get("selinux") == "Enforcing",
        "live": v.get("state") == "live", "binding": v.get("binding", "").endswith("/3-000e"),
        "driver_module": v.get("driver_module", "").endswith("/wcd_usbss_i2c"),
        "module": v.get("module") == hashlib.sha256(a.module.read_bytes()).hexdigest(),
        "vendor": v.get("vendor") == a.vendor_sha256,
        "vbmeta": v.get("vbmeta") == a.vbmeta_sha256,
        "build_id": bool(note) and note == expected_note,
    }
    report = {"status": "PASS_READ_ONLY_IDENTITY_AND_BINDING" if all(checks.values()) else "INCOMPLETE",
              "collected_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
              "values": v, "checks": checks, "build_id_note_hex": note.hex(),
              "limitations": ["No physical USB, audio, switching, charging or suspend test was performed."]}
    a.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(checks, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
