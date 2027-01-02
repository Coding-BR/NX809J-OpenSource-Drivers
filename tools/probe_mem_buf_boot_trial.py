#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only identity and dependency checks for the mem_buf boot trial."""
import argparse
import json
from pathlib import Path
import re
import shlex
import subprocess

from elftools.elf.elffile import ELFFile


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", required=True)
    for name in ("stock-dir", "images", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--mode", choices=("baseline", "trial"), default="trial")
    a = p.parse_args()
    images, candidate = (json.loads(x.read_text()) for x in (a.images, a.candidate))

    def shell(command):
        return subprocess.check_output([a.adb, "shell", "su", "-c", shlex.quote(command)],
                                       text=True, timeout=180).replace("\r", "").strip()

    def live_id(name):
        note = subprocess.check_output([a.adb, "exec-out", "su", "-c",
                                        "cat /sys/module/" + name + "/notes/.note.gnu.build-id"],
                                       timeout=30)
        if len(note) < 17 or note[:16].hex() != "040000001400000003000000474e5500":
            raise ValueError("Unexpected Build ID note")
        return note[16:].hex()

    def stock_id(name):
        with (a.stock_dir / (name + ".ko")).open("rb") as f:
            note = ELFFile(f).get_section_by_name(".note.gnu.build-id").data()
        if note[:16].hex() != "040000001400000003000000474e5500":
            raise ValueError("Unexpected stock Build ID note")
        return note[16:].hex()

    values = {k: shell(cmd) for k, cmd in {
        "model": "getprop ro.product.model", "kernel": "uname -r",
        "slot": "getprop ro.boot.slot_suffix", "boot": "getprop sys.boot_completed",
        "selinux": "getenforce",
        "vendor_boot": "sha256sum /dev/block/by-name/vendor_boot_a | cut -d ' ' -f 1",
        "vbmeta": "sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1",
    }.items()}
    for name in ("mem_buf", "mem_buf_dev", "mem_buf_msgq"):
        values[name + "_state"] = shell("cat /sys/module/" + name + "/initstate")
        values[name + "_build_id"] = live_id(name)
    for name in ("mem_buf_dev", "mem_buf_msgq"):
        values[name + "_holders"] = sorted(shell("ls /sys/module/" + name + "/holders").splitlines())
    expected = {
        "model": "NX809J", "kernel": "6.12.23-android16-5-gf1bdb13583da-ab13761046-4k",
        "slot": "_a", "boot": "1", "selinux": "Enforcing",
        "mem_buf_build_id": candidate["build_id"] if a.mode == "trial" else stock_id("mem_buf"),
        "mem_buf_dev_build_id": stock_id("mem_buf_dev"),
        "mem_buf_msgq_build_id": stock_id("mem_buf_msgq"),
    }
    for name in ("mem_buf", "mem_buf_dev", "mem_buf_msgq"):
        expected[name + "_state"] = "live"
    for name in ("vendor_boot", "vbmeta"):
        expected[name] = (images[name + "_sha256"] if a.mode == "trial"
                          else images["recovery_images"][name]["sha256"])
    failures = [k for k, v in expected.items() if values.get(k) != v]
    for name in ("mem_buf_dev", "mem_buf_msgq"):
        if "mem_buf" not in values[name + "_holders"]:
            failures.append(name + "_binding")
    errors = [line for line in shell("dmesg").splitlines()
              if re.search(r"(?:mem.buf|prepare.altmap)", line, re.I)
              and re.search(r"(?:failed|error|invalid|unknown symbol|disagrees about version)", line, re.I)]
    if errors:
        failures.append("kernel_error_markers")
    print(json.dumps({"status": "PASS_IDENTITY_AND_BINDING" if not failures else "NOT_VERIFIED",
                      "mode": a.mode, "read_only": True, "values": values,
                      "failures": failures, "kernel_error_marker_count": len(errors),
                      "limits": ["Graphics, audio, memory transfers and suspend/resume require functional tests."]},
                     indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
