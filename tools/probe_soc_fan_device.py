#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only fan module identity and binding checks. Avoids the speed-count read."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess

from elftools.elf.elffile import ELFFile


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", type=Path, required=True)
    p.add_argument("--module", type=Path, required=True)
    p.add_argument("--vendor-sha256", required=True)
    p.add_argument("--vbmeta-sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    script = r"""
printf 'model=%s\n' "$(getprop ro.product.model)"
printf 'slot=%s\n' "$(getprop ro.boot.slot_suffix)"
printf 'boot=%s\n' "$(getprop sys.boot_completed)"
printf 'selinux=%s\n' "$(getenforce)"
printf 'state=%s\n' "$(cat /sys/module/soc_fan/initstate)"
printf 'binding=%s\n' "$(readlink '/sys/bus/platform/drivers/soc,fan/c426000.spmi:pmh0101@1:qcom,fan@ef00')"
printf 'driver_module=%s\n' "$(readlink '/sys/bus/platform/drivers/soc,fan/module')"
printf 'enable=%s\n' "$(cat /sys/kernel/fan/fan_enable)"
printf 'level=%s\n' "$(cat /sys/kernel/fan/fan_speed_level)"
printf 'module=%s\n' "$(sha256sum /vendor_dlkm/lib/modules/soc_fan.ko | cut -d' ' -f1)"
printf 'vendor=%s\n' "$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d' ' -f1)"
printf 'vbmeta=%s\n' "$(sha256sum /dev/block/by-name/vbmeta_a | cut -d' ' -f1)"
"""
    def adb(*args):
        return subprocess.check_output([str(a.adb), *args], timeout=90)
    raw = adb("shell", "su -c 'sh -s' <<'FAN_EOF'\n" + script + "\nFAN_EOF")
    v = dict(line.split("=", 1) for line in raw.decode().replace("\r", "").splitlines()
             if "=" in line)
    note = adb("exec-out", "su -c 'cat /sys/module/soc_fan/notes/.note.gnu.build-id'")
    with a.module.open("rb") as f:
        local_note = ELFFile(f).get_section_by_name(".note.gnu.build-id").data()
    checks = {"model": v.get("model") == "NX809J", "slot": v.get("slot") == "_a",
              "boot": v.get("boot") == "1", "selinux": v.get("selinux") == "Enforcing",
              "live": v.get("state") == "live",
              "binding": "qcom,fan@ef00" in v.get("binding", ""),
              "driver_module": v.get("driver_module", "").endswith("/soc_fan"),
              "module": v.get("module") == hashlib.sha256(a.module.read_bytes()).hexdigest(),
              "vendor": v.get("vendor") == a.vendor_sha256,
              "vbmeta": v.get("vbmeta") == a.vbmeta_sha256,
              "build_id": bool(note) and note == local_note}
    report = {"status": "PASS_BOOT_IDENTITY_AND_REGISTRATION" if all(checks.values()) else "INCOMPLETE",
              "collected_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
              "values": v, "checks": checks, "build_id_note_hex": note.hex(),
              "limitations": ["No fan actuation or speed-count read was performed. Cooling and timing remain unverified."]}
    a.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(checks, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
