#!/usr/bin/env python3
"""Read-only NX809J stm_heartbeat preflight or post-boot identity check."""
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
    p.add_argument("--mode", choices=("preflight", "trial"), default="preflight")
    args = p.parse_args()
    images = json.loads((ROOT / "validation/stm-heartbeat-trial-images.json").read_text())
    candidate = json.loads((ROOT / "validation/stm-heartbeat-candidate.json").read_text())
    adb = [args.adb] + (["-s", args.serial] if args.serial else [])

    def shell(script):
        return subprocess.check_output(adb + ["shell", "su", "-c", shlex.quote(script)],
                                       text=True, timeout=120).replace("\r", "")

    script = """set -e
echo model=$(getprop ro.product.model)
echo slot=$(getprop ro.boot.slot_suffix)
echo boot=$(getprop sys.boot_completed)
echo selinux=$(getenforce)
echo link=$(cat /sys/class/stm_source/heartbeat.0/stm_source_link 2>/dev/null || true)
echo core=$(cat /sys/module/stm_core/initstate)
echo state=$(cat /sys/module/stm_heartbeat/initstate)
echo version=$(cat /sys/module/stm_heartbeat/version 2>/dev/null || true)
echo vendor=$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1)
echo vbmeta=$(sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1)
echo module=$(sha256sum /vendor_dlkm/lib/modules/stm_heartbeat.ko | cut -d ' ' -f 1)
echo note=$(od -An -tx1 /sys/module/stm_heartbeat/notes/.note.gnu.build-id 2>/dev/null | tr -d ' \\n' || true)
"""
    values = dict(line.split("=", 1) for line in shell(script).splitlines() if "=" in line)
    pair = images["test_sha256"] if args.mode == "trial" else images["recovery_sha256"]
    expected = {"model": "NX809J", "slot": "_a", "boot": "1", "selinux": "Enforcing",
                "core": "live", "state": "live", "vendor": pair["vendor_dlkm.img"], "vbmeta": pair["vbmeta.img"],
                "module": candidate["candidate_signed_sha256"] if args.mode == "trial"
                else candidate["stock_sha256"]}
    failures = [key for key, value in expected.items() if values.get(key) != value]
    if args.mode == "trial":
        if values.get("version") != candidate["candidate_version"]:
            failures.append("version")
        if not values.get("note", "").endswith(images["candidate_build_id"]):
            failures.append("build_id")
    log = shell("dmesg")
    errors = [line for line in log.splitlines() if re.search(
        r"stm_heartbeat.*(?:unknown symbol|disagrees about version|failed to load|cfi failure|registration failed)|"
        r"(?:kernel panic|Oops:|BUG:)", line, re.I)]
    if errors:
        failures.append("kernel_errors")
    print(json.dumps({"status": "PASS" if not failures else "NOT_VERIFIED",
                      "read_only": True, "mode": args.mode, "values": values,
                      "failures": failures, "error_markers": errors[-20:],
                      "limitation": "Heartbeat linking, timing and trace delivery require separate functional tests."},
                     indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
