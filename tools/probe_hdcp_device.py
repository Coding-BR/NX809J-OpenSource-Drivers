#!/usr/bin/env python3
"""Read-only NX809J HDCP identity and consumer check."""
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
echo "state=$(cat /sys/module/hdcp_qseecom_dlkm/initstate 2>/dev/null)"
echo "module=$(sha256sum /vendor_dlkm/lib/modules/hdcp_qseecom_dlkm.ko | cut -d ' ' -f 1)"
echo "vendor=$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1)"
echo "vbmeta=$(sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1)"
echo "holder=$(readlink /sys/module/hdcp_qseecom_dlkm/holders/msm_drm 2>/dev/null)"
echo "note=$(od -An -v -tx1 /sys/module/hdcp_qseecom_dlkm/notes/.note.gnu.build-id 2>/dev/null | tr -d ' \n')"
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    image = json.loads((ROOT / "validation/hdcp-image-preflight.json").read_text())
    signed = json.loads((ROOT / "validation/hdcp-signed-trial.json").read_text())
    output = subprocess.check_output([args.adb, "shell", "su -c " + shlex.quote(SCRIPT)],
                                     text=True, timeout=120)
    values = dict(line.split("=", 1) for line in output.splitlines() if "=" in line)
    expected = image["baseline" if args.baseline else "trial"]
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
        "consumer": values.get("holder", "").endswith("/msm_drm"),
    }
    if not args.baseline:
        note = bytes.fromhex(values.get("note", ""))
        checks["build_id"] = len(note) >= 16 and note[16:].hex() == signed["candidate_build_id"]
    print(json.dumps({"status": "PASS_BOOT_IDENTITY_AND_REGISTRATION" if all(checks.values()) else "FAIL",
                      "mode": "baseline" if args.baseline else "trial", "values": values,
                      "checks": checks, "limits": ["Protected playback and secure firmware interactions remain unverified."]}, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
