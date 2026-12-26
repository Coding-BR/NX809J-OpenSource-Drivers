#!/usr/bin/env python3
"""Read-only identity checks for the NX809J zte_ir baseline or candidate."""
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
    args = parser.parse_args()
    record = json.loads((ROOT / "validation/zte-ir-image-preflight.json").read_text())
    adb = [args.adb] + (["-s", args.serial] if args.serial else [])

    def call(*arguments):
        return subprocess.check_output(adb + list(arguments), timeout=90)

    def shell(command):
        return call("shell", command).decode().strip()

    def check(name, actual, expected):
        if actual != expected:
            raise SystemExit(f"FAIL {name}: observed {actual!r}, expected {expected!r}")
        return actual

    expected = record[args.expected]
    checks = {}
    for name, command, value in (
        ("device", "getprop ro.product.device", "NX809J"),
        ("slot", "getprop ro.boot.slot_suffix", "_a"),
        ("boot_completed", "getprop sys.boot_completed", "1"),
        ("kernel", "uname -r", record["kernel"]),
        ("selinux", "getenforce", "Enforcing"),
        ("initstate", "cat /sys/module/zte_ir/initstate", "live"),
        ("spi_driver", "readlink /sys/bus/spi/devices/spi15.0/driver",
         "../../../../../../../../bus/spi/drivers/zte_ir"),
        ("node", "if [ -c /dev/zte_ir ]; then echo present; else echo missing; fi", "present"),
    ):
        checks[name] = check(name, shell(command), value)
    checks["module_sha256"] = check("module hash",
        shell("sha256sum /vendor_dlkm/lib/modules/zte_ir.ko").split()[0],
        expected["module_sha256"])
    note = call("exec-out", "cat", "/sys/module/zte_ir/notes/.note.gnu.build-id")
    if len(note) < 16:
        raise SystemExit("FAIL malformed build-id note")
    namesz, descsz, kind = struct.unpack_from("<III", note)
    start = 12 + ((namesz + 3) & ~3)
    if kind != 3 or note[12:12 + namesz] != b"GNU\0" or start + descsz > len(note):
        raise SystemExit("FAIL malformed GNU build-id note")
    checks["build_id"] = check("runtime build id", note[start:start + descsz].hex(),
                               expected["build_id"])
    if args.partition_hashes:
        for name, path in (("vendor_dlkm", "/dev/block/mapper/vendor_dlkm_a"),
                           ("vbmeta", "/dev/block/by-name/vbmeta_a")):
            checks[name + "_sha256"] = check(name, shell("sha256sum " + path).split()[0],
                                             expected[name + "_sha256"])
    checks["signature_enforced"] = shell("cat /sys/module/module/parameters/sig_enforce")
    checks["refcount"] = shell("cat /sys/module/zte_ir/refcnt")
    print(json.dumps({"expected": args.expected, "checks": checks,
                      "scope": "read-only identity checks; no physical transmission"}, indent=2))


if __name__ == "__main__":
    main()
