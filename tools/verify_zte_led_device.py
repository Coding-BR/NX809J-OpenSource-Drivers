#!/usr/bin/env python3
"""Read-only NX809J zte_led identity and binding checks."""
import argparse
import json
from pathlib import Path
import shutil
import struct
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default=shutil.which("adb") or "adb")
    parser.add_argument("--serial")
    parser.add_argument("--expected", choices=("baseline", "candidate"), required=True)
    parser.add_argument("--partition-hashes", action="store_true")
    parser.add_argument("--record", type=Path,
                        default=ROOT / "validation/zte-led-wake-fix.json")
    args = parser.parse_args()
    record = json.loads(args.record.read_text())
    expected = record[args.expected]
    adb = [args.adb] + (["-s", args.serial] if args.serial else [])
    checks = {}

    def call(*words):
        return subprocess.check_output(adb + list(words), timeout=120)

    def shell(command):
        return call("shell", command).decode().strip()

    def check(name, value, wanted):
        if value != wanted:
            raise SystemExit(f"FAIL {name}: observed {value!r}, expected {wanted!r}")
        checks[name] = value

    for name, command, wanted in (
        ("device", "getprop ro.product.device", "NX809J"),
        ("slot", "getprop ro.boot.slot_suffix", "_a"),
        ("boot_completed", "getprop sys.boot_completed", "1"),
        ("kernel", "uname -r", record["kernel"]),
        ("selinux", "getenforce", "Enforcing"),
        ("module_state", "cat /sys/module/zte_led/initstate", "live"),
        ("zlog_state", "cat /sys/module/zlog_common/initstate", "live"),
    ):
        check(name, shell(command), wanted)
    check("module_sha256", shell("sha256sum /vendor_dlkm/lib/modules/zte_led.ko").split()[0],
          expected["module_sha256"])
    driver_name = "aw22xxx_led" if args.expected == "baseline" else "zte_led"
    binding = shell("readlink /sys/bus/i2c/devices/5-006a/driver")
    if not binding.endswith("/" + driver_name):
        raise SystemExit(f"FAIL binding: {binding!r}")
    checks["binding"] = "5-006a -> " + driver_name
    module = shell("readlink /sys/bus/i2c/drivers/" + driver_name + "/module")
    if not module.endswith("/zte_led"):
        raise SystemExit(f"FAIL driver module: {module!r}")
    checks["driver_module"] = "zte_led"
    note = call("exec-out", "cat", "/sys/module/zte_led/notes/.note.gnu.build-id")
    if len(note) < 16:
        raise SystemExit("FAIL malformed build-id note")
    namesz, descsz, kind = struct.unpack_from("<III", note)
    start = 12 + ((namesz + 3) & ~3)
    if kind != 3 or note[12:12 + namesz] != b"GNU\0" or start + descsz > len(note):
        raise SystemExit("FAIL malformed build-id note")
    check("build_id", note[start:start + descsz].hex(), expected["build_id"])
    if args.partition_hashes:
        for name, path in (("vendor_dlkm", "/dev/block/mapper/vendor_dlkm_a"),
                           ("vbmeta", "/dev/block/by-name/vbmeta_a")):
            check(name + "_sha256", shell("sha256sum " + path).split()[0],
                  expected[name + "_sha256"])
    checks["signature_enforced"] = shell("cat /sys/module/module/parameters/sig_enforce")
    checks["refcount"] = shell("cat /sys/module/zte_led/refcnt")
    print(json.dumps({"expected": args.expected, "checks": checks,
                      "scope": "read-only identity and binding, no LED operation"}, indent=2))


if __name__ == "__main__":
    main()
