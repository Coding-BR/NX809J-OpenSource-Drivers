#!/usr/bin/env python3
"""Read-only identity and devfreq inventory check for the NX809J Adreno governor."""
import argparse
import json
from pathlib import Path
import re
import shlex
import subprocess

ROOT = Path(__file__).resolve().parents[1]
NAME = "governor_msm_adreno_ro"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    p.add_argument("--mode", choices=("baseline", "trial"), default="trial")
    a = p.parse_args()
    audit = json.loads((ROOT / "validation/governor-msm-adreno-ro-candidate.json").read_text())
    images = json.loads((ROOT / "validation/governor-msm-adreno-ro-image-preflight.json").read_text())

    def shell(command):
        return subprocess.check_output([a.adb, "shell", "su", "-c", shlex.quote(command)],
            text=True, timeout=120).replace("\r", "").strip()

    script = """set -e
echo model=$(getprop ro.product.model)
echo slot=$(getprop ro.boot.slot_suffix)
echo boot=$(getprop sys.boot_completed)
echo selinux=$(getenforce)
echo state=$(cat /sys/module/governor_msm_adreno_ro/initstate)
echo refs=$(cat /sys/module/governor_msm_adreno_ro/refcnt)
echo holders=$(ls /sys/module/governor_msm_adreno_ro/holders | tr '\\n' ',')
echo gpu_devfreq=$(test -d /sys/class/devfreq/3d00000.qcom,kgsl-3d0 && echo present || echo absent)
echo gpu_governor=$(cat /sys/class/devfreq/3d00000.qcom,kgsl-3d0/governor 2>/dev/null || echo unavailable)
echo module=$(sha256sum /vendor_dlkm/lib/modules/governor_msm_adreno_ro.ko | cut -d ' ' -f 1)
echo vendor=$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1)
echo vbmeta=$(sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1)
"""
    values = dict(line.split("=", 1) for line in shell(script).splitlines() if "=" in line)
    note = subprocess.check_output([a.adb, "exec-out", "cat",
        f"/sys/module/{NAME}/notes/.note.gnu.build-id"], timeout=30)
    values["build_id"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    pair = images["recovery_sha256"] if a.mode == "baseline" else images["test_sha256"]
    expected = {"model": "NX809J", "slot": "_a", "boot": "1", "selinux": "Enforcing",
        "state": "live", "gpu_devfreq": "present",
        "module": audit["stock_sha256"] if a.mode == "baseline" else audit["candidate_signed_sha256"],
        "build_id": audit["stock_build_id"] if a.mode == "baseline" else audit["candidate_build_id"],
        "vendor": pair["vendor_dlkm.img"], "vbmeta": pair["vbmeta.img"]}
    failures = [key for key, value in expected.items() if values.get(key) != value]
    markers = sum(bool(re.search(
        r"(?:governor_msm_adreno_ro|msm.adreno.ro).*(?:failed|error|invalid)|"
        r"(?:Unknown symbol|disagrees about version).*adreno", line, re.I))
        for line in shell("dmesg").splitlines())
    if markers:
        failures.append("governor_kernel_error_markers")
    print(json.dumps({"status": "PASS" if not failures else "NOT_VERIFIED",
        "mode": a.mode, "read_only": True, "values": values, "failures": failures,
        "governor_error_marker_count": markers, "gpu_frequency_behavior_tested": False}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
