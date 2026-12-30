#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only QPaCE identity, platform binding and zram status checks."""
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
    parser.add_argument("--preflight", type=Path, default=Path("validation/qpace-drv-image-preflight.json"))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    expected = json.loads(args.preflight.read_text())

    def adb(*command):
        return subprocess.check_output([str(args.adb), *command], timeout=60)

    script = r"""
printf 'model=%s\n' "$(getprop ro.product.model)"
printf 'slot=%s\n' "$(getprop ro.boot.slot_suffix)"
printf 'boot=%s\n' "$(getprop sys.boot_completed)"
printf 'selinux=%s\n' "$(getenforce)"
printf 'kernel=%s\n' "$(uname -r)"
printf 'state=%s\n' "$(cat /sys/module/qpace_drv/initstate)"
printf 'binding=%s\n' "$(readlink /sys/bus/platform/drivers/qcom-qpace/soc:qcom,qpace@0x31400000)"
printf 'module=%s\n' "$(sha256sum /vendor_dlkm/lib/modules/qpace_drv.ko | cut -d' ' -f1)"
printf 'vendor=%s\n' "$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d' ' -f1)"
printf 'vbmeta=%s\n' "$(sha256sum /dev/block/by-name/vbmeta_a | cut -d' ' -f1)"
printf 'qpace_module=%s\n' "$(grep '^qpace_drv ' /proc/modules)"
printf 'zram_module=%s\n' "$(grep '^zram ' /proc/modules)"
printf 'zram_algorithm=%s\n' "$(cat /sys/block/zram0/comp_algorithm)"
printf 'zram_disksize=%s\n' "$(cat /sys/block/zram0/disksize)"
printf 'zram_mm_stat=%s\n' "$(cat /sys/block/zram0/mm_stat)"
"""
    output = adb("shell", "su -c 'sh -s' <<'QPACE_PROBE_EOF'\n" + script + "\nQPACE_PROBE_EOF")
    values = dict(line.split("=", 1) for line in output.decode().replace("\r", "").splitlines() if "=" in line)
    note = adb("exec-out", "su -c 'cat /sys/module/qpace_drv/notes/.note.gnu.build-id'")
    with args.candidate.open("rb") as stream:
        local_note = ELFFile(stream).get_section_by_name(".note.gnu.build-id").data()
    checks = dict(
        model=values.get("model") == "NX809J",
        slot=values.get("slot") == "_a",
        boot=values.get("boot") == "1",
        selinux=values.get("selinux") == "Enforcing",
        live=values.get("state") == "live",
        binding=values.get("binding", "").endswith("/soc:qcom,qpace@0x31400000"),
        module=values.get("module") == expected["candidate_signed_sha256"] == hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        vendor=values.get("vendor") == expected["test"]["vendor_dlkm.img"],
        vbmeta=values.get("vbmeta") == expected["test"]["vbmeta.img"],
        build_id=bool(note) and note == local_note,
        zram_present=values.get("zram_disksize", "0").isdigit() and int(values.get("zram_disksize", "0")) > 0,
    )
    report = dict(
        status="PASS_BOOT_IDENTITY" if all(checks.values()) else "INCOMPLETE",
        collected_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        values=values, checks=checks, build_id_note_hex=note.hex(),
        hardware_data_path_verified=False,
        limitations=["Platform binding and zram presence do not establish QPaCE DMA or compression use.",
                     "Physical power, interrupt and concurrency behavior remain unverified."],
    )
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(checks, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
