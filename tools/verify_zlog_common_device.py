#!/usr/bin/env python3
"""Read-only Android checks for the stock or prepared zlog_common replacement."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default=shutil.which("adb") or "adb")
    p.add_argument("--serial")
    p.add_argument("--expected", choices=("stock", "candidate"), required=True)
    p.add_argument("--partition-hashes", action="store_true")
    args = p.parse_args()
    record = json.loads((ROOT / "validation/zlog-common-image-preflight.json").read_text())
    adb = [args.adb] + (["-s", args.serial] if args.serial else [])

    def call(*cmd):
        return subprocess.check_output(adb + list(cmd), timeout=60)

    def shell(command):
        return call("shell", command).decode().strip()

    def check(name, actual, expected):
        if actual != expected:
            raise SystemExit(f"FAIL {name}: observed {actual!r}, expected {expected!r}")
        return actual

    expected = record[args.expected]
    checks = {}
    checks["device"] = check("device", shell("getprop ro.product.device"), "NX809J")
    checks["slot"] = check("slot", shell("getprop ro.boot.slot_suffix"), "_a")
    checks["boot_completed"] = check("boot", shell("getprop sys.boot_completed"), "1")
    checks["kernel"] = check("kernel", shell("uname -r"), record["kernel"])
    checks["initstate"] = check("initstate", shell("cat /sys/module/zlog_common/initstate"), "live")
    checks["module_sha256"] = check("module hash",
        shell("sha256sum /vendor_dlkm/lib/modules/zlog_common.ko").split()[0],
        expected["module_sha256"])
    note = call("exec-out", "cat", "/sys/module/zlog_common/notes/.note.gnu.build-id")
    if len(note) < 16:
        raise SystemExit("FAIL malformed build-id note")
    namesz, descsz, kind = struct.unpack_from("<III", note)
    start = 12 + ((namesz + 3) & ~3)
    if kind != 3 or note[12:12+namesz] != b"GNU\0" or start + descsz > len(note):
        raise SystemExit("FAIL malformed GNU build-id")
    checks["build_id"] = check("runtime build id", note[start:start+descsz].hex(), expected["build_id"])
    holders = sorted(shell("ls /sys/module/zlog_common/holders").split())
    missing = set(record["required_holders"]) - set(holders)
    if missing:
        raise SystemExit("FAIL missing holders: " + ", ".join(sorted(missing)))
    for group in record.get("alternative_holders", []):
        if not set(group).intersection(holders):
            raise SystemExit("FAIL missing all alternative holders: " + ", ".join(group))
    checks["holders"] = holders
    checks["device_nodes"] = check("device nodes",
        shell("if [ -c /dev/zlog_comm ] && [ -c /dev/zlog_exception ]; then echo present; else echo missing; fi"),
        "present")
    checks["selinux"] = check("SELinux", shell("getenforce"), "Enforcing")
    if args.partition_hashes:
        for name, path in (("vendor_dlkm", "/dev/block/mapper/vendor_dlkm_a"),
                           ("vbmeta", "/dev/block/by-name/vbmeta_a")):
            checks[name + "_sha256"] = check(name, shell("sha256sum " + path).split()[0],
                                               expected[name + "_sha256"])
    print(json.dumps({"expected": args.expected, "checks": checks,
                      "scope": "read-only identity and boot checks; behavior remains unproven"}, indent=2))


if __name__ == "__main__":
    main()
