#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check source-generated ZRAM imports against the installed provider files."""
import argparse
import hashlib
import json
from pathlib import Path
import shlex
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--symvers", type=Path, required=True)
    parser.add_argument("--provider-dir", type=Path, required=True)
    parser.add_argument("--adb", type=Path, help="Also verify live file hashes and Build IDs read-only")
    args = parser.parse_args()
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    expected = {"qpace_drv": {}, "zsmalloc": {}}
    for line in args.symvers.read_text().splitlines():
        crc, symbol, owner, *_ = line.split()
        if owner in expected:
            expected[owner][symbol] = crc.lower()
    results = {}
    for owner, symbols in expected.items():
        path = args.provider_dir / (owner + ".ko")
        output = subprocess.check_output(["modprobe", "--show-exports", str(path)], text=True)
        exports = {name: crc.lower() for crc, name in (line.split() for line in output.splitlines())}
        mismatches = {name: {"source": crc, "installed": exports.get(name)}
                      for name, crc in symbols.items() if exports.get(name) != crc}
        results[owner] = {"file_sha256": digest(path), "checked": len(symbols),
                          "mismatches": mismatches}
        if args.adb:
            from elftools.elf.elffile import ELFFile
            with path.open("rb") as stream:
                note = ELFFile(stream).get_section_by_name(".note.gnu.build-id").data()
            command = (f"sha256sum /vendor_dlkm/lib/modules/{owner}.ko; "
                       f"cat /sys/module/{owner}/initstate; "
                       f"od -An -v -tx1 /sys/module/{owner}/notes/.note.gnu.build-id")
            output = subprocess.check_output([str(args.adb), "shell", "su -c " + shlex.quote(command)],
                                             text=True).splitlines()
            live_sha = output[0].split()[0]
            state = output[1].strip()
            live_note = bytes.fromhex(" ".join(output[2:]))
            if live_sha != digest(path) or state != "live" or live_note != note:
                raise ValueError("Live provider identity differs: " + owner)
            results[owner]["live_identity_verified"] = True
    print(json.dumps({"symvers_sha256": digest(args.symvers), "providers": results,
                      "scope": "Export CRCs only. Provider runtime equivalence is unverified."}, indent=2))
    if not all(r["checked"] and not r["mismatches"] for r in results.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
