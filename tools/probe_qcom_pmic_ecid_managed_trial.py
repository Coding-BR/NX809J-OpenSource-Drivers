#!/usr/bin/env python3
"""Read-only post-boot identity and PMIC attribute checks. Never prints ECIDs."""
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
    p.add_argument("--baseline-digest", type=Path)
    a = p.parse_args()
    audit = json.loads((ROOT / "validation/qcom-pmic-ecid-managed-candidate.json").read_text())
    images = json.loads((ROOT / "validation/qcom-pmic-ecid-managed-image-preflight.json").read_text())

    def shell(command):
        return subprocess.check_output([a.adb, "shell", "su", "-c", shlex.quote(command)],
            text=True, timeout=120).replace("\r", "").strip()

    script = """set -e
echo model=$(getprop ro.product.model)
echo slot=$(getprop ro.boot.slot_suffix)
echo boot=$(getprop sys.boot_completed)
echo selinux=$(getenforce)
echo state=$(cat /sys/module/qcom_pmic_ecid/initstate)
echo module=$(sha256sum /vendor_dlkm/lib/modules/qcom-pmic-ecid.ko | cut -d ' ' -f 1)
echo vendor=$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1)
echo vbmeta=$(sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1)
n=0
valid=0
for f in /sys/class/qcom-pmic-ecid/*/ecid; do
 [ -r "$f" ] || continue
 n=$((n+1))
 if grep -Eq '^0x[0-9a-f]{24}$' "$f"; then valid=$((valid+1)); fi
done
echo count=$n
echo valid=$valid
"""
    values = dict(line.split("=", 1) for line in shell(script).splitlines() if "=" in line)
    note = subprocess.check_output([a.adb, "exec-out", "cat",
        "/sys/module/qcom_pmic_ecid/notes/.note.gnu.build-id"], timeout=30)
    values["build_id"] = note[16:].hex() if note[:16].hex() == "040000001400000003000000474e5500" else ""
    expected = {"model": "NX809J", "slot": "_a", "boot": "1", "selinux": "Enforcing",
        "state": "live", "module": audit["candidate_signed_sha256"],
        "build_id": audit["candidate_build_id"], "vendor": images["test_sha256"]["vendor_dlkm.img"],
        "vbmeta": images["test_sha256"]["vbmeta.img"],
        "count": str(images["device"]["ecid_attributes"]),
        "valid": str(images["device"]["valid_format_attributes"])}
    failures = [key for key, value in expected.items() if values.get(key) != value]
    matches = None
    if a.baseline_digest:
        command = """set -e
for f in /sys/class/qcom-pmic-ecid/*/ecid; do
 [ -r "$f" ] || continue
 grep -Eq '^0x[0-9a-f]{24}$' "$f"
 sha256sum "$f"
done | sort
"""
        fingerprint = hashlib.sha256(shell(command).encode()).hexdigest()
        matches = fingerprint == a.baseline_digest.read_text().strip()
        if not matches:
            failures.append("attribute_values_differ")
    log = shell("dmesg")
    markers = sum(bool(re.search(
        r"\b(?:kernel panic|Unknown symbol|disagrees about version)\b|\b(?:Oops:|BUG:)|"
        r"(?:qcom.pmic.ecid|pmic_ecid).*(?:failed|error|invalid)", line, re.I))
        for line in log.splitlines())
    if markers:
        failures.append("kernel_error_markers")
    print(json.dumps({"status": "PASS_BOOT_IDENTITY_AND_ATTRIBUTES" if not failures else "NOT_VERIFIED",
        "read_only": True, "values": values, "baseline_values_match": matches,
        "kernel_error_marker_count": markers, "failures": failures}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
