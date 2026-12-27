#!/usr/bin/env python3
"""Read-only NX809J stub codec baseline or post-boot identity and ALSA check."""
import argparse
import hashlib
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
    audit = json.loads((ROOT / "validation/stub_dlkm-candidate.json").read_text())
    images = json.loads((ROOT / "validation/stub-dlkm-image-preflight.json").read_text())

    def shell(command):
        return subprocess.check_output([a.adb, "shell", "su", "-c", shlex.quote(command)],
            text=True, timeout=120).replace("\r", "").strip()

    script = """set -e
echo model=$(getprop ro.product.model)
echo slot=$(getprop ro.boot.slot_suffix)
echo boot=$(getprop sys.boot_completed)
echo selinux=$(getenforce)
echo state=$(cat /sys/module/stub_dlkm/initstate)
echo driver_module=$(readlink -f /sys/bus/platform/drivers/msm-stub-codec/module)
echo bound_driver=$(readlink -f /sys/bus/platform/devices/soc:qcom,msm-stub-codec/driver)
echo version=$(cat /sys/module/stub_dlkm/version 2>/dev/null || true)
echo module=$(sha256sum /vendor_dlkm/lib/modules/stub_dlkm.ko | cut -d ' ' -f 1)
echo vendor=$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1)
echo vbmeta=$(sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1)
"""
    values = dict(line.split("=", 1) for line in shell(script).splitlines() if "=" in line)
    note = subprocess.check_output([a.adb, "exec-out", "cat",
        "/sys/module/stub_dlkm/notes/.note.gnu.build-id"], timeout=30)
    values["build_id"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    cards, pcm = shell("cat /proc/asound/cards"), shell("cat /proc/asound/pcm")
    values["alsa_cards_sha256"] = hashlib.sha256(cards.encode()).hexdigest()
    values["alsa_pcm_sha256"] = hashlib.sha256(pcm.encode()).hexdigest()
    values["stub_dai_entries"] = sum("msm-stub-" in line for line in pcm.splitlines())
    pair = images["recovery_sha256"] if a.mode == "baseline" else images["test_sha256"]
    expected = {"model": "NX809J", "slot": "_a", "boot": "1", "selinux": "Enforcing",
        "state": "live", "driver_module": "/sys/module/stub_dlkm",
        "bound_driver": "/sys/bus/platform/drivers/msm-stub-codec",
        "module": audit["stock_sha256"] if a.mode == "baseline" else audit["candidate_signed_sha256"],
        "build_id": audit["stock_build_id"] if a.mode == "baseline" else audit["candidate_build_id"],
        "vendor": pair["vendor_dlkm.img"], "vbmeta": pair["vbmeta.img"],
        "alsa_cards_sha256": images["device"]["alsa_cards_sha256"],
        "alsa_pcm_sha256": images["device"]["alsa_pcm_sha256"],
        "stub_dai_entries": images["device"]["stub_dai_entries"]}
    if a.mode == "trial":
        expected["version"] = audit["candidate_version"]
    failures = [key for key, value in expected.items() if values.get(key) != value]
    markers = sum(bool(re.search(
        r"\b(?:kernel panic|Unknown symbol|disagrees about version)\b|\b(?:Oops:|BUG:)|"
        r"(?:stub_dlkm|msm-stub-codec).*(?:failed|error|invalid)", line, re.I))
        for line in shell("dmesg").splitlines())
    if markers:
        failures.append("kernel_error_markers")
    print(json.dumps({"status": "PASS" if not failures else "NOT_VERIFIED",
        "mode": a.mode, "read_only": True, "values": values, "failures": failures,
        "kernel_error_marker_count": markers, "physical_audio_tested": False}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
