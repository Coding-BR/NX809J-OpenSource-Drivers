#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only boot, identity and platform binding checks for PM8941 power key."""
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
    parser.add_argument("--preflight", type=Path,
                        default=Path("validation/pm8941-pwrkey-image-preflight.json"))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    expected = json.loads(args.preflight.read_text())
    script = r"""
printf 'model=%s\n' "$(getprop ro.product.model)"
printf 'slot=%s\n' "$(getprop ro.boot.slot_suffix)"
printf 'boot=%s\n' "$(getprop sys.boot_completed)"
printf 'selinux=%s\n' "$(getenforce)"
printf 'kernel=%s\n' "$(uname -r)"
printf 'state=%s\n' "$(cat /sys/module/pm8941_pwrkey/initstate)"
printf 'power=%s\n' "$(readlink /sys/bus/platform/drivers/pm8941-pwrkey/c426000.spmi:pmk8850@0:pon_hlos@1300:pwrkey)"
printf 'resin=%s\n' "$(readlink /sys/bus/platform/drivers/pm8941-pwrkey/c426000.spmi:pmk8850@0:pon_hlos@1300:resin)"
printf 'module=%s\n' "$(sha256sum /vendor_dlkm/lib/modules/pm8941-pwrkey.ko | cut -d' ' -f1)"
printf 'vendor=%s\n' "$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d' ' -f1)"
printf 'vbmeta=%s\n' "$(sha256sum /dev/block/by-name/vbmeta_a | cut -d' ' -f1)"
"""

    def adb(*command):
        return subprocess.check_output([str(args.adb), *command], timeout=60)

    output = adb("shell", "su -c 'sh -s' <<'PM_PROBE_EOF'\n" + script + "\nPM_PROBE_EOF")
    values = dict(line.split("=", 1) for line in output.decode().replace("\r", "").splitlines()
                  if "=" in line)
    note = adb("exec-out", "su -c 'cat /sys/module/pm8941_pwrkey/notes/.note.gnu.build-id'")
    with args.candidate.open("rb") as stream:
        local_note = ELFFile(stream).get_section_by_name(".note.gnu.build-id").data()
    checks = {
        "model": values.get("model") == "NX809J", "slot": values.get("slot") == "_a",
        "boot": values.get("boot") == "1", "selinux": values.get("selinux") == "Enforcing",
        "live": values.get("state") == "live",
        "power_binding": values.get("power", "").endswith(":pwrkey"),
        "resin_binding": values.get("resin", "").endswith(":resin"),
        "module": values.get("module") == expected["candidate_signed_sha256"] ==
                  hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "vendor": values.get("vendor") == expected["test"]["vendor_dlkm.img"],
        "vbmeta": values.get("vbmeta") == expected["test"]["vbmeta.img"],
        "build_id": bool(note) and note == local_note,
    }
    report = {"status": "PASS_BOOT_IDENTITY_AND_REGISTRATION" if all(checks.values()) else "INCOMPLETE",
              "collected_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "values": values, "checks": checks, "build_id_note_hex": note.hex(),
              "limitations": ["Registration does not verify physical key events, long presses or suspend."]}
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(checks, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
