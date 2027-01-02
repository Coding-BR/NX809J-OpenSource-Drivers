#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read the PMU identity, binding and registered event source after an authorized boot."""
import argparse
import json
from pathlib import Path
import re
import shlex
import subprocess


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    p.add_argument("--images", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--mode", choices=("baseline", "trial"), default="trial")
    a = p.parse_args()
    images, candidate = (json.loads(x.read_text()) for x in (a.images, a.candidate))

    def shell(command):
        return subprocess.check_output([a.adb, "shell", "su", "-c", shlex.quote(command)],
                                       text=True, timeout=120).replace("\r", "").strip()

    def build_id(name):
        note = subprocess.check_output([a.adb, "exec-out", "su", "-c",
                                        "cat /sys/module/" + name + "/notes/.note.gnu.build-id"], timeout=30)
        return note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else None

    commands = {"model": "getprop ro.product.device", "kernel": "uname -r",
                "slot": "getprop ro.boot.slot_suffix", "boot": "getprop sys.boot_completed",
                "selinux": "getenforce", "state": "cat /sys/module/qcom_llcc_pmu/initstate",
                "holders": "ls /sys/module/qcom_llcc_pmu/holders",
                "platform_module": "readlink -f /sys/bus/platform/drivers/qcom-llcc-pmu/module",
                "platform_devices": "ls /sys/bus/platform/drivers/qcom-llcc-pmu",
                "event_type": "cat /sys/bus/event_source/devices/llcc-pmu/type",
                "vendor_boot": "sha256sum /dev/block/by-name/vendor_boot_a | cut -d ' ' -f 1",
                "vbmeta": "sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1",
                "vendor_dlkm": "sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1"}
    values = {k: shell(cmd) for k, cmd in commands.items()}
    for k in ("holders", "platform_devices"):
        values[k] = sorted(values[k].splitlines())
    values["build_id"] = build_id("qcom_llcc_pmu")
    values["llcc_build_id"] = build_id("llcc_qcom")
    pair = images["test_sha256" if a.mode == "trial" else "recovery_sha256"]
    expected = {"model": "NX809J", "slot": "_a", "boot": "1", "selinux": "Enforcing",
                "state": "live", "platform_module": "/sys/module/qcom_llcc_pmu",
                "build_id": candidate["candidate_build_id" if a.mode == "trial" else "stock_build_id"],
                "llcc_build_id": "7c7b5c710dbd18ad9dd383b0e9fd9139f3339d86",
                "vendor_boot": pair["vendor_boot.img"], "vbmeta": pair["vbmeta.img"],
                "vendor_dlkm": "419b0edbdba8e73bf75738f4d4943732ef058197a3aa8c69398d07c71c6ed813"}
    failures = [k for k, v in expected.items() if values.get(k) != v]
    if "6.12.23" not in values["kernel"]:
        failures.append("kernel")
    if "31095000.llcc-pmu" not in values["platform_devices"]:
        failures.append("platform_binding")
    if "qcom_pmu_lib" not in values["holders"]:
        failures.append("holder")
    if not values["event_type"].isdigit() or int(values["event_type"]) <= 0:
        failures.append("event_type")
    errors = [line for line in shell("dmesg").splitlines()
              if re.search(r"(?:qcom.llcc.pmu|llcc_pmu|llccpmu).*(?:failed|error|invalid)|"
                           r"(?:unknown symbol|disagrees about version).*llcc", line, re.I)]
    if errors:
        failures.append("kernel_error_markers")
    print(json.dumps({"status": "PASS_IDENTITY_AND_BINDING" if not failures else "NOT_VERIFIED",
                      "mode": a.mode, "read_only": True, "values": values, "failures": failures,
                      "kernel_error_marker_count": len(errors), "counter_measurement": False,
                      "limits": ["No PMU counters or suspend/resume tested."]}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
