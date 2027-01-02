#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read LLCC identity and platform binding after a separately authorized boot."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    p.add_argument("--images", type=Path, required=True, help="Offline image preparation report")
    p.add_argument("--candidate", type=Path, required=True, help="Candidate record")
    p.add_argument("--mode", choices=("baseline", "trial"), default="trial")
    a = p.parse_args()
    images, candidate = (json.loads(x.read_text()) for x in (a.images, a.candidate))

    def shell(command):
        return subprocess.check_output([a.adb, "shell", "su", "-c", shlex.quote(command)],
                                       text=True, timeout=120).replace("\r", "").strip()

    commands = {"model": "getprop ro.product.device", "kernel": "uname -r",
                "slot": "getprop ro.boot.slot_suffix", "boot": "getprop sys.boot_completed",
                "selinux": "getenforce", "state": "cat /sys/module/llcc_qcom/initstate",
                "holders": "ls /sys/module/llcc_qcom/holders",
                "platform_module": "readlink -f /sys/bus/platform/drivers/qcom-llcc/module",
                "platform_devices": "ls /sys/bus/platform/drivers/qcom-llcc",
                "vendor_boot": "sha256sum /dev/block/by-name/vendor_boot_a | cut -d ' ' -f 1",
                "vbmeta": "sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1",
                "vendor_dlkm": "sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1"}
    values = {k: shell(cmd) for k, cmd in commands.items()}
    for key in ("holders", "platform_devices"):
        values[key] = sorted(values[key].splitlines())
    note = subprocess.check_output([a.adb, "exec-out", "su", "-c",
                                     "cat /sys/module/llcc_qcom/notes/.note.gnu.build-id"], timeout=30)
    values["build_id"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else None
    pair = images["test_sha256" if a.mode == "trial" else "recovery_sha256"]
    expected = {"model": "NX809J", "slot": "_a", "boot": "1", "selinux": "Enforcing",
                "state": "live", "platform_module": "/sys/module/llcc_qcom",
                "build_id": candidate["candidate_build_id" if a.mode == "trial" else "stock_build_id"],
                "vendor_boot": pair["vendor_boot.img"], "vbmeta": pair["vbmeta.img"],
                "vendor_dlkm": "419b0edbdba8e73bf75738f4d4943732ef058197a3aa8c69398d07c71c6ed813"}
    failures = [key for key, val in expected.items() if values.get(key) != val]
    if "6.12.23" not in values["kernel"]:
        failures.append("kernel")
    if "31800000.cache-controller" not in values["platform_devices"]:
        failures.append("platform_binding")
    if not {"camera", "msm_drm", "msm_eva", "msm_kgsl", "msm_video"}.issubset(values["holders"]):
        failures.append("holders")
    errors = [line for line in shell("dmesg").splitlines()
              if re.search(r"(?:llcc.qcom|qcom.llcc|llcc_qcom).*(?:failed|error|invalid)|"
                           r"(?:unknown symbol|disagrees about version).*llcc", line, re.I)]
    if errors:
        failures.append("kernel_error_markers")
    print(json.dumps({"status": "PASS_IDENTITY_AND_BINDING" if not failures else "NOT_VERIFIED",
                      "mode": a.mode, "read_only": True, "values": values, "failures": failures,
                      "kernel_error_marker_count": len(errors), "physical_cache_tested": False,
                      "limits": ["No direct cache measurements or suspend/resume test."]}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
