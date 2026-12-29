#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read Wi-Fi module build IDs over ADB without changing the device."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import struct
import subprocess

from elftools.elf.elffile import ELFFile


def elf_id(path):
    with path.open("rb") as f:
        elf = ELFFile(f)
        section = elf.get_section_by_name(".note.gnu.build-id")
        if section is None:
            raise ValueError("Missing build ID: " + str(path))
        return next(n["n_desc"] for n in section.iter_notes() if n["n_type"] == "NT_GNU_BUILD_ID")


def note_id(data):
    if len(data) < 12:
        raise ValueError("Incomplete build ID note")
    namesz, descsz, typ = struct.unpack_from("<III", data)
    off = 12 + ((namesz + 3) & ~3)
    if typ != 3 or data[12:12 + namesz].rstrip(b"\0") != b"GNU" or off + descsz > len(data):
        raise ValueError("Invalid build ID note")
    return data[off:off + descsz].hex()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    p.add_argument("--module", action="append", required=True, metavar="NAME=STOCK_ELF")
    p.add_argument("--candidate", action="append", default=[], metavar="NAME=ELF")
    a = p.parse_args()

    def paths(items):
        result = {}
        for item in items:
            name, path = item.split("=", 1)
            if not re.fullmatch(r"[A-Za-z0-9_]+", name) or name in result:
                raise ValueError("Invalid or repeated module name")
            result[name] = Path(path)
        return result

    stock, candidates = paths(a.module), paths(a.candidate)
    if not candidates.keys() <= stock.keys():
        raise ValueError("Each candidate needs a stock module")

    def read(remote):
        return subprocess.run([a.adb, "exec-out", "su", "-c", "cat " + remote],
                              check=True, capture_output=True, timeout=20).stdout

    modules = {}
    for name, path in sorted(stock.items()):
        loaded = note_id(read("/sys/module/" + name + "/notes/.note.gnu.build-id"))
        original = elf_id(path)
        row = {"loaded_build_id": loaded, "stock_build_id": original, "matches_stock": loaded == original}
        if name in candidates:
            candidate = elf_id(candidates[name])
            row.update(candidate_build_id=candidate, matches_candidate=loaded == candidate)
        modules[name] = row
    print(json.dumps({
        "scope": "Read-only ADB sysfs build IDs. Matching IDs do not prove runtime behavior.",
        "observed_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "wlan0_operstate": read("/sys/class/net/wlan0/operstate").decode().strip(),
        "wlan0_carrier": read("/sys/class/net/wlan0/carrier").decode().strip(),
        "modules": modules,
    }, indent=2))


if __name__ == "__main__":
    main()
