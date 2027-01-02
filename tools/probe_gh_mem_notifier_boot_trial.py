#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only checks for the qcom_tzmem boot trial and its provider chain."""
import argparse
import json
from pathlib import Path
import re
import shlex
import subprocess

from elftools.elf.elffile import ELFFile

PREVIOUS = {
    "mem_buf": "mem-buf", "mem_buf_msgq": "mem-buf-msgq", "mem_buf_dev": "mem-buf-dev",
    "gh_msgq": "gh-msgq", "gh_arm_drv": "gh-arm-drv", "gh_dbl": "gh-dbl", "gh_rm_drv": "gh-rm-drv", "qcom_tzmem": "qcom-tzmem", "qcom_scm": "qcom-scm", "mem_prot": "mem-prot", "gh_rm_heap_manager": "gh-rm-heap-manager",
}
ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock-dir", "images", "candidate"):
        p.add_argument("--" + name, required=True, type=Path)
    p.add_argument("--adb", required=True)
    p.add_argument("--mode", choices=("baseline", "trial"), default="trial")
    a = p.parse_args()
    images = json.loads(a.images.read_text())
    candidate = json.loads(a.candidate.read_text())

    def shell(command):
        return subprocess.check_output([a.adb, "shell", "su", "-c", shlex.quote(command)],
                                       text=True, timeout=180).replace("\r", "").strip()

    def note_id(note):
        if len(note) < 17 or note[:16].hex() != "040000001400000003000000474e5500":
            raise ValueError("Unexpected Build ID note")
        return note[16:].hex()

    def stock_id(name):
        with (a.stock_dir / (name + ".ko")).open("rb") as f:
            return note_id(ELFFile(f).get_section_by_name(".note.gnu.build-id").data())

    modules = ("gh_mem_notifier", *PREVIOUS)
    values = {k: shell(cmd) for k, cmd in {
        "model": "getprop ro.product.model", "kernel": "uname -r",
        "slot": "getprop ro.boot.slot_suffix", "boot": "getprop sys.boot_completed",
        "selinux": "getenforce",
        "vendor_boot": "sha256sum /dev/block/by-name/vendor_boot_a | cut -d ' ' -f 1",
        "vbmeta": "sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1",
    }.items()}
    for name in modules:
        values[name + "_state"] = shell("cat /sys/module/" + name + "/initstate")
        note = subprocess.check_output([a.adb, "exec-out", "su", "-c",
                                        "cat /sys/module/" + name + "/notes/.note.gnu.build-id"], timeout=30)
        values[name + "_build_id"] = note_id(note)
    values["gh_mem_notifier_holders"] = sorted(shell("ls /sys/module/gh_mem_notifier/holders").splitlines())
    values["mem_prot_holders"] = sorted(shell("ls /sys/module/mem_prot/holders").splitlines())
    values["gh_rm_drv_holders"] = sorted(shell("ls /sys/module/gh_rm_drv/holders").splitlines())
    expected = {
        "model": "NX809J", "kernel": "6.12.23-android16-5-gf1bdb13583da-ab13761046-4k",
        "slot": "_a", "boot": "1", "selinux": "Enforcing",
        "gh_mem_notifier_build_id": candidate["build_id"] if a.mode == "trial" else stock_id("gh_mem_notifier"),
    }
    for name, record in PREVIOUS.items():
        expected[name + "_build_id"] = json.loads(
            (ROOT / ("validation/" + record + "-signed-trial-20270102.json")).read_text())["build_id"]
    for name in modules:
        expected[name + "_state"] = "live"
    for name in ("vendor_boot", "vbmeta"):
        expected[name] = (images[name + "_sha256"] if a.mode == "trial"
                          else images["recovery_images"][name]["sha256"])
    failures = [k for k, v in expected.items() if values.get(k) != v]
    if not {"mem_buf_dev", "gh_tlmm_vm_mem_access", "msm_drm"}.issubset(values["gh_mem_notifier_holders"]):
        failures.append("gh_mem_notifier_holders")
    if "gh_mem_notifier" not in values["gh_rm_drv_holders"]:
        failures.append("gh_rm_drv_binding")
    errors = [line for line in shell("dmesg").splitlines() if re.search(r"gh.mem.notifier", line, re.I)
              and re.search(r"failed|error|invalid|unknown symbol|disagrees about version", line, re.I)]
    if errors:
        failures.append("kernel_error_markers")
    print(json.dumps({"status": "PASS_IDENTITY_AND_BINDING" if not failures else "NOT_VERIFIED",
                      "mode": a.mode, "read_only": True, "values": values, "failures": failures,
                      "kernel_error_marker_count": len(errors),
                      "limits": ["Direct memory notifications and suspend/resume remain untested."]}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
