#!/usr/bin/env python3
"""Read-only post-boot identity check for the NX809J heap_mem_ext_v01 trial."""
import argparse
import json
from pathlib import Path
import re
import shlex
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    p.add_argument("--serial")
    a = p.parse_args()
    adb = [a.adb] + (["-s", a.serial] if a.serial else [])
    audit = json.loads((ROOT / "validation/heap_mem_ext_v01-candidate.json").read_text())
    images = json.loads((ROOT / "validation/heap_mem_ext_v01-image-preflight.json").read_text())

    def shell(command):
        return subprocess.check_output(
            adb + ["shell", "su", "-c", shlex.quote(command)], text=True, timeout=120
        ).replace("\r", "").strip()

    script = """set -e
echo model=$(getprop ro.product.model)
echo slot=$(getprop ro.boot.slot_suffix)
echo boot=$(getprop sys.boot_completed)
echo selinux=$(getenforce)
echo state=$(cat /sys/module/heap_mem_ext_v01/initstate)
echo consumer=$(cat /sys/module/msm_memshare/initstate)
echo refcnt=$(cat /sys/module/heap_mem_ext_v01/refcnt)
echo holders=$(ls /sys/module/heap_mem_ext_v01/holders | tr '\\n' ',')
echo module=$(sha256sum /vendor_dlkm/lib/modules/heap_mem_ext_v01.ko | cut -d ' ' -f 1)
echo vendor=$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1)
echo vbmeta=$(sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1)
"""
    values = dict(line.split("=", 1) for line in shell(script).splitlines() if "=" in line)
    note = subprocess.check_output(adb + ["exec-out", "cat",
        "/sys/module/heap_mem_ext_v01/notes/.note.gnu.build-id"], timeout=30)
    values["build_id"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    expected = {
        "model": "NX809J", "slot": "_a", "boot": "1", "selinux": "Enforcing",
        "state": "live", "consumer": "live", "build_id": audit["candidate_build_id"],
        "module": audit["candidate_signed_sha256"], "vendor": images["test_sha256"]["vendor_dlkm.img"],
        "vbmeta": images["test_sha256"]["vbmeta.img"],
    }
    failures = [k for k, v in expected.items() if values.get(k) != v]
    if "msm_memshare" not in values.get("holders", "").split(","):
        failures.append("consumer_holder")
    errors = [line[:400] for line in shell("dmesg").splitlines() if re.search(
        r"\b(?:kernel panic|Unknown symbol|disagrees about version)\b|\b(?:Oops:|BUG:)|"
        r"(?:heap_mem_ext_v01|msm_memshare).*(?:failed|error|invalid)", line, re.I)]
    if errors:
        failures.append("kernel_errors")
    print(json.dumps({"status": "PASS_BOOT_AND_IDENTITY" if not failures else "NOT_VERIFIED",
        "read_only": True, "values": values, "failures": failures,
        "error_markers": errors[-20:], "qmi_function_tested": False}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
