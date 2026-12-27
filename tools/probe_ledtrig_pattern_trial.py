#!/usr/bin/env python3
"""Read-only post-boot identity and trigger registration check for NX809J."""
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
    images = json.loads((ROOT / "validation/ledtrig-pattern-trial-images.json").read_text())
    candidate = json.loads((ROOT / "validation/ledtrig-pattern-candidate.json").read_text())
    adb = [a.adb] + (["-s", a.serial] if a.serial else [])

    def shell(command):
        return subprocess.check_output(adb + ["shell", "su", "-c", shlex.quote(command)],
                                       text=True, timeout=120).replace("\r", "")

    script = """set -e
echo model=$(getprop ro.product.model)
echo slot=$(getprop ro.boot.slot_suffix)
echo boot=$(getprop sys.boot_completed)
echo selinux=$(getenforce)
echo state=$(cat /sys/module/ledtrig_pattern/initstate)
echo version=$(cat /sys/module/ledtrig_pattern/version)
echo note=$(od -An -tx1 /sys/module/ledtrig_pattern/notes/.note.gnu.build-id | tr -d ' \\n')
echo module=$(sha256sum /vendor_dlkm/lib/modules/ledtrig-pattern.ko | cut -d ' ' -f 1)
echo vendor=$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1)
echo vbmeta=$(sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1)
echo reboot_mode=$(cat /sys/module/reboot_mode/version)
for f in /sys/class/leds/*/trigger; do
 if [ -r "$f" ] && grep -qw pattern "$f"; then echo "trigger_path=$f"; fi
done
"""
    lines = shell(script).splitlines()
    values = dict(line.split("=", 1) for line in lines if "=" in line)
    paths = [line.split("=", 1)[1] for line in lines if line.startswith("trigger_path=")]
    values.pop("trigger_path", None)
    expected = {"model": "NX809J", "slot": "_a", "boot": "1", "selinux": "Enforcing",
                "state": "live", "version": candidate["candidate_version"],
                "module": candidate["candidate_signed_sha256"],
                "vendor": images["test_sha256"]["vendor_dlkm.img"],
                "vbmeta": images["test_sha256"]["vbmeta.img"],
                "reboot_mode": "coding-br-reboot-mode-1"}
    failures = [key for key, value in expected.items() if values.get(key) != value]
    if not values.get("note", "").endswith(candidate["candidate_build_id"]):
        failures.append("build_id")
    if not paths:
        failures.append("pattern_trigger_registration")
    log = shell("dmesg")
    errors = [line for line in log.splitlines() if re.search(
        r"ledtrig.pattern.*(?:unknown symbol|disagrees about version|failed to load|cfi failure|registration failed)|"
        r"\b(?:kernel panic|Oops:|BUG:)", line, re.I)]
    if errors:
        failures.append("kernel_errors")
    print(json.dumps({"status": "PASS_BOOT_IDENTITY_AND_REGISTRATION" if not failures else "NOT_VERIFIED",
                      "read_only": True, "values": values, "trigger_paths": paths,
                      "failures": failures, "error_markers": errors[-20:],
                      "physical_pattern_test": False}, indent=2))
    if failures:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
