#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check GSI boot identity and binding without changing the phone."""
import argparse
import datetime
import json
from pathlib import Path
import shlex
import subprocess

from probe_gsim_preflight import build_note, sha


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", type=Path, required=True)
    p.add_argument("--mode", choices=("stock", "trial"), required=True)
    p.add_argument("--output", type=Path, required=True)
    root = Path(__file__).resolve().parents[1] / "validation"
    p.add_argument("--preflight", type=Path, default=root / "gsim-recheck/device-preflight.json")
    p.add_argument("--image-record", type=Path, default=root / "gsim-recheck/image-preflight.json")
    p.add_argument("--signed-record", type=Path, default=root / "gsim-signed-trial.json")
    a = p.parse_args()
    pre = json.loads(a.preflight.read_text())
    images = json.loads(a.image_record.read_text())["images"]
    signed = json.loads(a.signed_record.read_text())

    def read(*cmd):
        return subprocess.check_output([str(a.adb), "exec-out", *cmd])

    def value(*cmd):
        return read(*cmd).decode().strip()

    def privileged(cmd):
        return subprocess.check_output([str(a.adb), "shell", "su -c " + shlex.quote(cmd)],
                                       text=True).strip()

    checks = {}
    checks["model"] = value("getprop", "ro.product.model") == "NX809J"
    checks["slot"] = value("getprop", "ro.boot.slot_suffix") == "_a"
    checks["boot"] = value("getprop", "sys.boot_completed") == "1"
    checks["selinux"] = value("getenforce") == "Enforcing"
    installed = read("cat", "/vendor_dlkm/lib/modules/gsim.ko")
    expected_hash = pre["stock_sha256"] if a.mode == "stock" else signed["candidate_signed_sha256"]
    expected_id = pre["running_build_id"] if a.mode == "stock" else pre["candidate_build_id"]
    checks["module_file"] = sha(installed) == expected_hash
    note = read("cat", "/sys/module/gsim/notes/.note.gnu.build-id")
    checks["running_identity"] = note[16:].hex() == expected_id and note == build_note(installed)
    checks["module_live"] = value("cat", "/sys/module/gsim/initstate") == "live"
    holders = value("ls", "-1", "/sys/module/gsim/holders").splitlines()
    checks["holders"] = sorted(holders) == sorted(pre["holders"])
    for name, entry in pre["holders"].items():
        data = read("cat", f"/vendor_dlkm/lib/modules/{name}.ko")
        checks["holder_" + name] = (sha(data) == entry["sha256"] and
            read("cat", f"/sys/module/{name}/notes/.note.gnu.build-id") == build_note(data) and
            value("cat", f"/sys/module/{name}/initstate") == "live")
    hashes = privileged("sha256sum /dev/block/mapper/vendor_dlkm_a /dev/block/by-name/vbmeta_a")
    partitions = {Path(path).name: digest for digest, path in (line.split() for line in hashes.splitlines())}
    expected = images["recovery" if a.mode == "stock" else "test"]
    checks["partitions"] = (partitions.get("vendor_dlkm_a") == expected["vendor_dlkm"] and
                            partitions.get("vbmeta_a") == expected["vbmeta"])
    interfaces = {}
    for name in value("ls", "-1", "/sys/class/net").splitlines():
        if name != "lo" and all(c.isalnum() or c in "_.-" for c in name):
            interfaces[name] = value("cat", f"/sys/class/net/{name}/operstate")
    routes = value("ip", "route", "show", "default")
    # Store only interface names, avoiding network addresses.
    fields = routes.split()
    default_interface = fields[fields.index("dev") + 1] if "dev" in fields else None
    report = dict(collected_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                  mode=a.mode, status="PASS_BOOT_IDENTITY_AND_BINDING" if all(checks.values()) else "FAIL",
                  checks=checks, running_build_id=note[16:].hex(), holders=holders,
                  interfaces=interfaces, default_interface=default_interface,
                  scope="Read-only boot, identity and binding. Network traffic and suspend are untested.")
    a.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
