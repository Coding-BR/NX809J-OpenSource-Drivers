#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Collect read-only IMEM identity and observed proc values over ADB."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import struct
import subprocess


def build_id(note):
    if len(note) < 16:
        raise ValueError("Truncated ELF note")
    namesz, descsz, kind = struct.unpack_from("<III", note)
    offset = 12 + ((namesz + 3) & ~3)
    end = offset + descsz
    if (kind != 3 or note[12:12 + namesz] != b"GNU\0" or not descsz
            or end > len(note) or len(note) != offset + ((descsz + 3) & ~3)):
        raise ValueError("Invalid GNU build ID note")
    return note[offset:end].hex()


def collect(adb, deployment):
    def read(*args):
        return subprocess.check_output([adb, "exec-out", *args])

    def value(*args):
        return read(*args).decode().strip()

    model = value("getprop", "ro.product.model")
    boot = value("getprop", "sys.boot_completed")
    if model != "NX809J" or boot != "1":
        raise ValueError("Expected a booted NX809J")
    state = value("cat", "/sys/module/zte_imem_info/initstate")
    note = build_id(read("cat", "/sys/module/zte_imem_info/notes/.note.gnu.build-id"))
    digest = hashlib.sha256(read("cat", "/vendor_dlkm/lib/modules/zte_imem_info.ko")).hexdigest()
    proc = {path: value("cat", "/proc/" + path) for path in (
        "vendor_imem/board_id", "driver/board_id",
        "vendor_imem/ddr_id", "driver/ddr_id")}
    return {
        "collected_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "model": model, "boot_completed": True,
        "kernel": value("uname", "-r"),
        "slot": value("getprop", "ro.boot.slot_suffix"),
        "module_state": state, "live_build_id": note, "installed_sha256": digest,
        "matches_recorded_build_id": note == deployment["module_build_id"],
        "matches_recorded_sha256": digest == deployment["module_sha256"],
        "proc": proc, "board_interfaces_agree": proc["vendor_imem/board_id"] == proc["driver/board_id"],
        "ddr_interfaces_agree": proc["vendor_imem/ddr_id"] == proc["driver/ddr_id"],
        "scope": "Read-only identity and proc observations. No new installation or full equivalence test."
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    parser.add_argument("--deployment", type=Path, default=Path(__file__).resolve().parents[1] /
                        "validation/imem-deployment.json")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = collect(args.adb, json.loads(args.deployment.read_text()))
    text = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(text)
    print(text, end="")
    if not (report["module_state"] == "live" and report["matches_recorded_build_id"]
            and report["matches_recorded_sha256"] and report["board_interfaces_agree"]
            and report["ddr_interfaces_agree"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
