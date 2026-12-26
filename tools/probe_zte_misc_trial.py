#!/usr/bin/env python3
"""Read-only post-boot checks for the protected NX809J trial."""
import argparse
import json
from pathlib import Path
import re
import shlex
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
MODULES = ("zte_misc", "zte_charger_policy")
NODES = ("policy_enable", "policy_cap_min", "policy_cap_max", "demo_charging_policy",
         "expired_charging_policy", "charging_time_sec")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    parser.add_argument("--samples", type=int, default=2)
    parser.add_argument("--interval", type=int, default=15)
    args = parser.parse_args()
    if args.samples < 1 or args.interval < 0:
        parser.error("Invalid sampling parameters")

    def shell(command):
        return subprocess.check_output([args.adb, "shell", "su", "-c", shlex.quote(command)],
                                       text=True, timeout=45).replace("\r", "")

    signature = json.loads((ROOT / "validation/zte-misc-protected-signature.json").read_text())
    images = json.loads((ROOT / "validation/zte-misc-protected-image.json").read_text())
    command = ["set -e", 'echo slot=$(getprop ro.boot.slot_suffix)',
               'echo boot_completed=$(getprop sys.boot_completed)', 'echo selinux=$(getenforce)',
               'echo kernel=$(uname -r)',
               'test -L /sys/bus/platform/drivers/zte_charger_policy/soc:charger_policy_service',
               'echo policy_bound=1']
    for name in MODULES:
        for field in ("initstate", "version", "srcversion", "refcnt"):
            command.append(f'echo {name}.{field}=$(cat /sys/module/{name}/{field})')
    for node in NODES:
        command.append(f'echo node.{node}=$(cat /sys/module/zte_misc/parameters/{node})')
    for field in ("status", "capacity", "health", "temp"):
        command.append(f'echo battery.{field}=$(cat /sys/class/power_supply/battery/{field})')
    paths = {"vendor_dlkm": "/dev/block/mapper/vendor_dlkm_a",
             "vbmeta": "/dev/block/by-name/vbmeta_a"}
    paths.update({name: f"/vendor_dlkm/lib/modules/{name}.ko" for name in MODULES})
    for name, path in paths.items():
        command.append(f'echo hash.{name}=$(sha256sum {path} | cut -d " " -f 1)')
    samples, failures = [], []
    for iteration in range(args.samples):
        output = shell("; ".join(command))
        values = dict(line.split("=", 1) for line in output.splitlines() if "=" in line)
        for key, expected in (("slot", "_a"), ("boot_completed", "1"), ("policy_bound", "1")):
            if values.get(key) != expected:
                failures.append(f"sample {iteration}: {key} mismatch")
        for name in MODULES:
            expected = {"initstate": "live", "version": "coding-br-protected-1",
                        "srcversion": signature["modules"][name]["srcversion"]}
            for field, value in expected.items():
                if values.get(f"{name}.{field}") != value:
                    failures.append(f"sample {iteration}: {name}.{field} mismatch")
        expected_hashes = {name: images["test_sha256"][name + ".img"] for name in ("vendor_dlkm", "vbmeta")}
        expected_hashes.update({name: signature["modules"][name]["signed_sha256"] for name in MODULES})
        for name, expected in expected_hashes.items():
            if values.get("hash." + name) != expected:
                failures.append(f"sample {iteration}: {name} hash mismatch")
        for node in NODES:
            if not re.fullmatch(r"-?\d+", values.get("node." + node, "")):
                failures.append(f"sample {iteration}: {node} did not return a number")
        samples.append(values)
        if iteration + 1 < args.samples:
            time.sleep(args.interval)
    log = shell("dmesg")
    pattern = re.compile(r"unknown symbol|disagrees about version|cfi failure|kernel panic|Oops:|BUG:|runtime initialization failed", re.I)
    errors = [line for line in log.splitlines() if pattern.search(line)]
    if errors:
        failures.append("Kernel error markers found")
    print(json.dumps({"status": "FAIL" if failures else "PASS", "read_only": True,
                      "samples": samples, "kernel_error_markers": errors[-30:],
                      "failures": failures}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
