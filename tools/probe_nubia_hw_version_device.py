#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only identity, binding and board-attribute checks for the Nubia HW trial."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import subprocess

from elftools.elf.elffile import ELFFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--preflight", type=Path, default=Path("validation/nubia-hw-version-image-preflight.json"))
    parser.add_argument("--baseline", type=Path, default=Path("validation/nubia-hw-version-before.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    expected = json.loads(args.preflight.read_text())
    baseline = json.loads(args.baseline.read_text())["attributes"]

    def adb(*command):
        return subprocess.check_output([str(args.adb), *command], timeout=60)

    script = r"""
printf 'model=%s\n' "$(getprop ro.product.model)"
printf 'slot=%s\n' "$(getprop ro.boot.slot_suffix)"
printf 'boot=%s\n' "$(getprop sys.boot_completed)"
printf 'selinux=%s\n' "$(getenforce)"
printf 'kernel=%s\n' "$(uname -r)"
printf 'state=%s\n' "$(cat /sys/module/nubia_hw_version/initstate)"
printf 'binding=%s\n' "$(readlink /sys/bus/platform/drivers/nubia_hw_ver_gpio/soc:nubia_hw_gpio_ctrl)"
printf 'module=%s\n' "$(sha256sum /vendor_dlkm/lib/modules/nubia_hw_version.ko | cut -d' ' -f1)"
printf 'vendor=%s\n' "$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d' ' -f1)"
printf 'vbmeta=%s\n' "$(sha256sum /dev/block/by-name/vbmeta_a | cut -d' ' -f1)"
for name in pcb_version rf_version charge_version hml_version; do
 printf '%s=%s\n' "$name" "$(cat "/sys/nubia_hw_version/$name" 2>/dev/null)"
done
"""
    output = adb("shell", "su -c 'sh -s' <<'NUBIA_PROBE_EOF'\n" + script + "\nNUBIA_PROBE_EOF")
    values = dict(line.split("=", 1) for line in output.decode().replace("\r", "").splitlines() if "=" in line)
    attributes = {name: values.get(name) for name in baseline}
    note = adb("exec-out", "su -c 'cat /sys/module/nubia_hw_version/notes/.note.gnu.build-id'")
    with args.candidate.open("rb") as stream:
        local_note = ELFFile(stream).get_section_by_name(".note.gnu.build-id").data()
    checks = dict(
        model=values.get("model") == "NX809J", slot=values.get("slot") == "_a",
        boot=values.get("boot") == "1", selinux=values.get("selinux") == "Enforcing",
        live=values.get("state") == "live",
        binding=values.get("binding", "").endswith("/soc:nubia_hw_gpio_ctrl"),
        module=values.get("module") == expected["candidate_signed_sha256"] == hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        vendor=values.get("vendor") == expected["test"]["vendor_dlkm.img"],
        vbmeta=values.get("vbmeta") == expected["test"]["vbmeta.img"],
        build_id=bool(note) and note == local_note,
        board_attributes=all(attributes.values()) and attributes == baseline,
    )
    report = dict(status="PASS_BOOT_IDENTITY_AND_ATTRIBUTES" if all(checks.values()) else "INCOMPLETE",
                  collected_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  values=values, attributes=attributes, checks=checks, build_id_note_hex=note.hex(),
                  limitations=["Read-only attributes match the previous boot; independent GPIO accuracy and concurrency remain unverified."])
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(checks, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
