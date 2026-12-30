#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only identity and binding checks for the GPIO keys trial."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import subprocess

from elftools.elf.elffile import ELFFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--preflight", type=Path, default=Path("validation/gpio-keys-nubia-image-preflight.json"))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    expected = json.loads(args.preflight.read_text())
    def adb(*command):
        return subprocess.check_output([str(args.adb), *command], timeout=30)
    def sha(data):
        return hashlib.sha256(data).hexdigest()
    script = """
printf 'model=%s\n' "$(getprop ro.product.model)"
printf 'slot=%s\n' "$(getprop ro.boot.slot_suffix)"
printf 'boot=%s\n' "$(getprop sys.boot_completed)"
printf 'selinux=%s\n' "$(getenforce)"
printf 'kernel=%s\n' "$(uname -r)"
printf 'state=%s\n' "$(cat /sys/module/gpio_keys_nubia/initstate)"
printf 'binding=%s\n' "$(readlink /sys/bus/platform/drivers/gpio-keys_nubia/soc:gpio_keys_nubia)"
printf 'module=%s\n' "$(sha256sum /vendor_dlkm/lib/modules/gpio_keys_nubia.ko | cut -d' ' -f1)"
printf 'vendor=%s\n' "$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d' ' -f1)"
printf 'vbmeta=%s\n' "$(sha256sum /dev/block/by-name/vbmeta_a | cut -d' ' -f1)"
printf 'gamekey_status=%s\n' "$(cat /sys/devices/platform/soc/soc:gpio_keys_nubia/GamekeyStatus)"
printf 'input_name=%s\n' "$(cat /sys/class/input/event3/device/name 2>/dev/null)"
"""
    output = adb("shell", "su -c 'sh -s' <<'GPIO_PROBE_EOF'\n" + script + "\nGPIO_PROBE_EOF").decode().replace("\r", "")
    values = dict(line.split("=", 1) for line in output.splitlines() if "=" in line)
    note = adb("exec-out", "su -c 'cat /sys/module/gpio_keys_nubia/notes/.note.gnu.build-id'")
    with args.candidate.open("rb") as stream:
        elf = ELFFile(stream)
        local_note = elf.get_section_by_name(".note.gnu.build-id").data()
    checks = dict(model=values.get("model") == "NX809J", slot=values.get("slot") == "_a",
                  boot=values.get("boot") == "1", selinux=values.get("selinux") == "Enforcing",
                  live=values.get("state") == "live", binding=bool(values.get("binding")),
                  module=values.get("module") == expected["candidate_signed_sha256"] == sha(args.candidate.read_bytes()),
                  vendor=values.get("vendor") == expected["test"]["vendor_dlkm.img"],
                  vbmeta=values.get("vbmeta") == expected["test"]["vbmeta.img"],
                  build_id=bool(note) and note == local_note)
    report = dict(status="PASS_BOOT_IDENTITY" if all(checks.values()) else "INCOMPLETE",
                  collected_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  values=values, checks=checks, build_id_note_hex=note.hex(),
                  physical_events_verified=False, wakeup_verified=False)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(checks, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
