#!/usr/bin/env python3
"""Read-only NX809J power-supply trial probe. Never loads or writes modules."""
import argparse
import json
from pathlib import Path
import re
import shlex
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    args = parser.parse_args()
    images = json.loads((ROOT / "validation/zte-power-supply-trial-images.json").read_text())
    signature = json.loads((ROOT / "validation/zte-power-supply-trial-signature.json").read_text())
    command = """set -e
echo model=$(getprop ro.product.model)
echo slot=$(getprop ro.boot.slot_suffix)
echo boot=$(getprop sys.boot_completed)
echo selinux=$(getenforce)
echo kernel=$(uname -r)
echo state=$(cat /sys/module/zte_power_supply/initstate)
echo version=$(cat /sys/module/zte_power_supply/version 2>/dev/null || true)
echo srcversion=$(cat /sys/module/zte_power_supply/srcversion 2>/dev/null || true)
echo holders=$(ls /sys/module/zte_power_supply/holders | tr '\\n' ',')
echo vendor=$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1)
echo vbmeta=$(sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1)
echo module=$(sha256sum /vendor_dlkm/lib/modules/zte_power_supply.ko | cut -d ' ' -f 1)
for f in status capacity health temp; do echo battery.$f=$(cat /sys/class/power_supply/battery/$f); done
"""
    def shell(script):
        return subprocess.check_output([args.adb, "shell", "su", "-c", shlex.quote(script)],
                                       text=True, timeout=90).replace("\r", "")
    values = dict(line.split("=", 1) for line in shell(command).splitlines() if "=" in line)
    log = shell("dmesg")
    errors = [line for line in log.splitlines() if re.search(
        r"(zte_power_supply.*(?:unknown symbol|fail|disagree|error)|"
        r"(?:unknown symbol|disagrees about version|cfi failure).*zte_|"
        r"Kernel panic|Oops:|BUG:)", line, re.I)]
    expected = {"model": "NX809J", "slot": "_a", "boot": "1", "selinux": "Enforcing",
                "state": "live", "version": "coding-br-power-supply-1",
                "vendor": images["test_sha256"]["vendor_dlkm.img"],
                "vbmeta": images["test_sha256"]["vbmeta.img"],
                "module": signature["candidate_signed_sha256"]}
    failures = [key for key, value in expected.items() if values.get(key) != value]
    if errors:
        failures.append("kernel_error_markers")
    if not {"qti_battery_charger", "zte_charger_policy"}.issubset(
            set(values.get("holders", "").split(","))):
        failures.append("holders")
    status = "PASS" if not failures else "CANDIDATE_NOT_VERIFIED"
    print(json.dumps({"status": status, "read_only": True, "values": values,
                      "failures": failures, "kernel_error_markers": errors[-20:],
                      "limitation": "Read-only checks do not establish full charging behavior."}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
