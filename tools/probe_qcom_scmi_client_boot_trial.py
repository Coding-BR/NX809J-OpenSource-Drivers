#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only checks of SCMI client identity and registered devices after boot."""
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

    commands = {
        "model": "getprop ro.product.device", "kernel": "uname -r",
        "slot": "getprop ro.boot.slot_suffix", "boot": "getprop sys.boot_completed",
        "selinux": "getenforce", "state": "cat /sys/module/qcom_scmi_client/initstate",
        "holders": "ls /sys/module/qcom_scmi_client/holders",
        "driver_module": "readlink -f /sys/bus/scmi_protocol/drivers/qcom-scmi-driver/module",
        "devices": "ls /sys/bus/scmi_protocol/drivers/qcom-scmi-driver",
        "bound_nodes": "for d in /sys/bus/scmi_protocol/drivers/qcom-scmi-driver/scmi_dev.*; do grep ^OF_FULLNAME= $d/uevent | cut -d = -f 2-; done",
        "pmu_lib_state": "cat /sys/module/qcom_pmu_lib/initstate",
        "vendor_boot": "sha256sum /dev/block/by-name/vendor_boot_a | cut -d ' ' -f 1",
        "vbmeta": "sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1",
        "vendor_dlkm": "sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1",
    }
    values = {k: shell(cmd) for k, cmd in commands.items()}
    for k in ("holders", "devices", "bound_nodes"):
        values[k] = sorted(values[k].splitlines())
    for name in ("qcom_scmi_client", "llcc_qcom", "qcom_llcc_pmu", "qcom_pmu_lib"):
        values[name + "_build_id"] = build_id(name)
    pair = images["test_sha256" if a.mode == "trial" else "recovery_sha256"]
    expected = {
        "model": "NX809J", "slot": "_a", "boot": "1", "selinux": "Enforcing",
        "state": "live", "driver_module": "/sys/module/qcom_scmi_client",
        "pmu_lib_state": "live",
        "qcom_scmi_client_build_id": candidate["candidate_build_id" if a.mode == "trial" else "stock_build_id"],
        "llcc_qcom_build_id": "7c7b5c710dbd18ad9dd383b0e9fd9139f3339d86",
        "qcom_llcc_pmu_build_id": "4789dd347cab993f562465dadd21c1e993183639",
        "qcom_pmu_lib_build_id": "05672fd9abecc22f560d45bcbd6067fbf5169a79",
        "vendor_boot": pair["vendor_boot.img"], "vbmeta": pair["vbmeta.img"],
        "vendor_dlkm": "419b0edbdba8e73bf75738f4d4943732ef058197a3aa8c69398d07c71c6ed813",
    }
    failures = [k for k, v in expected.items() if values.get(k) != v]
    if "6.12.23" not in values["kernel"]:
        failures.append("kernel")
    if set(values["bound_nodes"]) != {"/soc/qcom,cpucp-scmi/protocol@80", "/soc/qcom,pdp-scmi/protocol@80"}:
        failures.append("scmi_device_nodes")
    if not {"coresight_uetm", "cpucp_log", "llcc_heuristics", "memlat", "mpam",
            "mpam_msc_slc", "qcom_pmu_lib", "qti_dynamic_hw_trip", "slc_perfmon"}.issubset(values["holders"]):
        failures.append("holders")
    errors = [line for line in shell("dmesg").splitlines()
              if re.search(r"(?:qcom.scmi.client|qcom.scmi.driver|scmi_dev).*"
                           r"(?:failed|error|invalid)|(?:unknown symbol|disagrees about version).*scmi", line, re.I)]
    if errors:
        failures.append("kernel_error_markers")
    print(json.dumps({"status": "PASS_IDENTITY_AND_BINDING" if not failures else "NOT_VERIFIED",
                      "mode": a.mode, "read_only": True, "values": values, "failures": failures,
                      "kernel_error_marker_count": len(errors),
                      "limits": ["SCMI transfers and suspend/resume were not directly tested."]}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
