#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only identity and character-device checks for the SMCInvoke trial."""
import argparse
import json
from pathlib import Path
import shlex
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = r'''
echo "model=$(getprop ro.product.model)"
echo "kernel=$(uname -r)"
echo "slot=$(getprop ro.boot.slot_suffix)"
echo "boot=$(getprop sys.boot_completed)"
echo "selinux=$(getenforce)"
echo "state=$(cat /sys/module/smcinvoke_dlkm/initstate 2>/dev/null)"
echo "module=$(sha256sum /vendor_dlkm/lib/modules/smcinvoke_dlkm.ko | cut -d ' ' -f 1)"
echo "vendor=$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1)"
echo "vbmeta=$(sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1)"
echo "class=$(readlink /sys/class/smcinvoke/smcinvoke 2>/dev/null)"
echo "char=$([ -c /dev/smcinvoke ] && echo yes || echo no)"
echo "note=$(od -An -v -tx1 /sys/module/smcinvoke_dlkm/notes/.note.gnu.build-id 2>/dev/null | tr -d ' \n')"
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    image = json.loads((ROOT / "validation/smcinvoke-image-preflight.json").read_text())
    signed = json.loads((ROOT / "validation/smcinvoke-signed-trial.json").read_text())
    before = json.loads((ROOT / "validation/smcinvoke-device-preflight.json").read_text())
    output = subprocess.check_output([args.adb, "shell", "su -c " + shlex.quote(SCRIPT)],
                                     text=True, timeout=120)
    values = dict(line.split("=", 1) for line in output.splitlines() if "=" in line)
    expected = image["baseline" if args.baseline else "trial"]
    build_id = (before["providers"]["smcinvoke_dlkm"]["build_id"] if args.baseline
                else signed["candidate_build_id"])
    note = bytes.fromhex(values.get("note", ""))
    checks = {
        "model": values.get("model") == "NX809J",
        "kernel": values.get("kernel") == image["device_readonly"]["kernel"],
        "slot": values.get("slot") == "_a",
        "boot": values.get("boot") == "1",
        "selinux": values.get("selinux") == "Enforcing",
        "state": values.get("state") == "live",
        "module": values.get("module") == signed["stock_sha256" if args.baseline else "candidate_signed_sha256"],
        "vendor": values.get("vendor") == expected["vendor_dlkm_a"],
        "vbmeta": values.get("vbmeta") == expected["vbmeta_a"],
        "build_id": note[:16].hex() == "040000001400000003000000474e5500" and note[16:].hex() == build_id,
        "class": values.get("class", "").endswith("/smcinvoke"),
        "character_device": values.get("char") == "yes",
    }
    result = {"status": "PASS_BOOT_IDENTITY_AND_REGISTRATION" if all(checks.values()) else "FAIL",
              "mode": "baseline" if args.baseline else "trial", "values": values, "checks": checks,
              "limits": ["Device registration does not prove secure-world calls or protected playback."]}
    print(json.dumps(result, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
