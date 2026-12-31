#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only identity and dependency checks for the NX809J GSI module."""
import argparse
import datetime
import hashlib
import io
import json
import os
from pathlib import Path
import shlex
import subprocess

from elftools.elf.elffile import ELFFile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def build_note(data):
    elf = ELFFile(io.BytesIO(data))
    section = elf.get_section_by_name(".note.gnu.build-id")
    if section is None:
        raise ValueError("Missing build ID")
    return section.data()


def versions(path, option):
    output = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in output.splitlines())}


def versions_bytes(data, option):
    # Avoid writing a device module to a temporary disk with limited quota.
    fd = os.memfd_create("nx809j-module", os.MFD_CLOEXEC)
    try:
        with os.fdopen(os.dup(fd), "wb") as stream:
            stream.write(data)
        output = subprocess.check_output(["modprobe", option, f"/proc/self/fd/{fd}"],
                                         text=True, pass_fds=(fd,))
        return {name: crc for crc, name in (line.split() for line in output.splitlines())}
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("adb", "stock", "candidate"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    def read(*command):
        return subprocess.check_output([str(args.adb), "exec-out", *command])

    def value(*command):
        return read(*command).decode().strip()

    def root(command):
        return subprocess.check_output(
            [str(args.adb), "shell", "su -c " + shlex.quote(command)], text=True
        ).strip()

    model, slot = value("getprop", "ro.product.model"), value("getprop", "ro.boot.slot_suffix")
    if (model, slot, value("getprop", "sys.boot_completed"), root("id -u")) != ("NX809J", "_a", "1", "0"):
        raise SystemExit("Expected a booted, rooted NX809J on slot A")
    stock = args.stock.read_bytes()
    installed = read("cat", "/vendor_dlkm/lib/modules/gsim.ko")
    if installed != stock:
        raise SystemExit("Installed GSI differs from pinned stock")
    note = read("cat", "/sys/module/gsim/notes/.note.gnu.build-id")
    if note != build_note(stock) or value("cat", "/sys/module/gsim/initstate") != "live":
        raise SystemExit("Running GSI identity mismatch")
    imports = versions(args.candidate, "--show-modversions")
    exports = versions(args.candidate, "--show-exports")
    if imports != versions(args.stock, "--show-modversions") or exports != versions(args.stock, "--show-exports"):
        raise SystemExit("GSI symbol versions differ")
    holders = value("ls", "/sys/module/gsim/holders").splitlines()
    consumers = {}
    for name in holders:
        if not name.replace("_", "").isalnum():
            raise SystemExit("Invalid holder name")
        data = read("cat", f"/vendor_dlkm/lib/modules/{name}.ko")
        if read("cat", f"/sys/module/{name}/notes/.note.gnu.build-id") != build_note(data):
            raise SystemExit("Holder identity mismatch: " + name)
        if value("cat", f"/sys/module/{name}/initstate") != "live":
            raise SystemExit("Holder is not live: " + name)
        used = {n: crc for n, crc in versions_bytes(data, "--show-modversions").items() if n in exports}
        if not used or any(exports[n] != crc for n, crc in used.items()):
            raise SystemExit("Holder CRC mismatch: " + name)
        consumers[name] = dict(sha256=sha(data), matching_imports=len(used))
    hashes = root("sha256sum /dev/block/mapper/vendor_dlkm_a /dev/block/by-name/vbmeta_a")
    partitions = {Path(path).name: digest for digest, path in (line.split() for line in hashes.splitlines())}
    if set(partitions) != {"vendor_dlkm_a", "vbmeta_a"} or any(len(h) != 64 for h in partitions.values()):
        raise SystemExit("Invalid partition hashes")
    report = dict(collected_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                  scope="Read-only identity, versions and partition hashes. No installation or hardware test.",
                  model=model, slot=slot, kernel=value("uname", "-r"), boot_completed=True,
                  selinux=value("getenforce"), stock_sha256=sha(stock), running_build_id=note[16:].hex(),
                  candidate_sha256=sha(args.candidate.read_bytes()),
                  candidate_build_id=build_note(args.candidate.read_bytes())[16:].hex(),
                  matching_imports=len(imports), matching_exports=len(exports), holders=consumers,
                  partitions=partitions)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("model", "slot", "running_build_id", "holders", "partitions")}, indent=2))


if __name__ == "__main__":
    main()
