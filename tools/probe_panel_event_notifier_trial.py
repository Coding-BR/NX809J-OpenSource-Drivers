#!/usr/bin/env python3
"""Read-only NX809J panel notifier identity and consumer check."""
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
    p.add_argument("--mode", choices=("baseline", "trial"), default="trial")
    a = p.parse_args()
    audit = json.loads((ROOT / "validation/panel-event-notifier-candidate.json").read_text())
    images = json.loads((ROOT / "validation/panel-event-notifier-image-preflight.json").read_text())

    def shell(command):
        return subprocess.check_output([a.adb, "shell", "su", "-c", shlex.quote(command)],
            text=True, timeout=120).replace("\r", "").strip()

    script = """set -e
echo model=$(getprop ro.product.model)
echo slot=$(getprop ro.boot.slot_suffix)
echo boot=$(getprop sys.boot_completed)
echo selinux=$(getenforce)
echo state=$(cat /sys/module/panel_event_notifier/initstate)
echo holders=$(ls /sys/module/panel_event_notifier/holders | tr '\\n' ',')

echo module=$(sha256sum /vendor_dlkm/lib/modules/panel_event_notifier.ko | cut -d ' ' -f 1)
echo vendor=$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1)
echo vbmeta=$(sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1)
"""
    values = dict(line.split("=", 1) for line in shell(script).splitlines() if "=" in line)
    note = subprocess.check_output([a.adb, "exec-out", "cat",
        "/sys/module/panel_event_notifier/notes/.note.gnu.build-id"], timeout=30)
    values["build_id"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    pair = images["recovery_sha256"] if a.mode == "baseline" else images["test_sha256"]
    expected = {"model": "NX809J", "slot": "_a", "boot": "1", "selinux": "Enforcing",
        "state": "live",
        "module": audit["stock_sha256"] if a.mode == "baseline" else audit["candidate_signed_sha256"],
        "build_id": audit["stock_build_id"] if a.mode == "baseline" else audit["candidate_build_id"],
        "vendor": pair["vendor_dlkm.img"], "vbmeta": pair["vbmeta.img"]}
    failures = [key for key, value in expected.items() if values.get(key) != value]
    holders = set(values.get("holders", "").split(","))
    if not {"msm_drm", "qti_amoled_ecm", "qti_battery_charger", "zte_fingerprint", "zte_tpd"} <= holders:
        failures.append("consumer_holders")
    markers = sum(bool(re.search(r"(?:panel.event.notifier.dlkm|panel_event_notifier|audio_pdr_service).*(?:failed|error|invalid)|"
        r"(?:Unknown symbol|disagrees about version).*panel.event.notifier", line, re.I))
        for line in shell("dmesg").splitlines())
    if markers:
        failures.append("kernel_error_markers")
    print(json.dumps({"status": "PASS" if not failures else "NOT_VERIFIED", "mode": a.mode,
        "read_only": True, "values": values, "failures": failures,
        "kernel_error_marker_count": markers, "panel_event_delivery_tested": False}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
