#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only NX809J identity check for EVA and its selected providers."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess

from elftools.elf.elffile import ELFFile


def identity(path):
    with path.open("rb") as f:
        elf = ELFFile(f)
        section = elf.get_section_by_name(".note.gnu.build-id")
        build_id = None
        if section:
            for note in section.iter_notes():
                if note["n_type"] == "NT_GNU_BUILD_ID":
                    build_id = note["n_desc"]
    src = subprocess.check_output(["modinfo", "-F", "srcversion", str(path)], text=True).strip()
    return {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "build_id": build_id, "srcversion": src or None}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", required=True)
    p.add_argument("--inventory", type=Path, required=True)
    p.add_argument("--pair", nargs=4, action="append", metavar=("MODULE", "FILE", "STOCK", "CANDIDATE"), required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()

    def shell(cmd):
        return subprocess.check_output([a.adb, "shell", cmd], text=True).strip()

    if shell("getprop ro.product.model") != "NX809J" or shell("getprop sys.boot_completed") != "1":
        raise SystemExit("Expected a booted NX809J")
    slot = shell("getprop ro.boot.slot_suffix")
    loaded = {line.split()[0].replace("-", "_") for line in shell("cat /proc/modules").splitlines() if line.split()}
    inventory = json.loads(a.inventory.read_text())["modules"]
    result = {}
    for name, filename, stock, candidate in a.pair:
        if not re.fullmatch(r"[A-Za-z0-9_]+", name) or not re.fullmatch(r"[A-Za-z0-9_-]+\.ko", filename):
            raise SystemExit("Invalid module name")
        old, new = identity(Path(stock)), identity(Path(candidate))
        note = subprocess.run([a.adb, "exec-out", "cat",
                               f"/sys/module/{name}/notes/.note.gnu.build-id"], capture_output=True)
        raw = note.stdout if note.returncode == 0 else b""
        live_id = raw[16:].hex() if raw[:16].hex() == "040000001400000003000000474e5500" else None
        src = shell(f"cat /sys/module/{name}/srcversion 2>/dev/null || true") or None
        copies = inventory.get(name, {}).get("copies", [])
        mounted = None
        if any(c["source"] == "vendor_dlkm" for c in copies):
            line = shell(f"sha256sum /vendor_dlkm/lib/modules/{filename} 2>/dev/null || true")
            m = re.match(r"([0-9a-f]{64})\s", line)
            mounted = m.group(1) if m else None
        result[name] = {
            "loaded": name in loaded, "live_build_id": live_id, "live_srcversion": src,
            "build_id_matches_stock": bool(live_id and live_id == old["build_id"]),
            "build_id_matches_candidate": bool(live_id and live_id == new["build_id"]),
            "srcversion_matches_stock": bool(src and src == old["srcversion"]),
            "srcversion_matches_candidate": bool(src and src == new["srcversion"]),
            "stock": old, "candidate": new, "mounted_vendor_dlkm_sha256": mounted,
            "historical_inventory_locations": sorted({c["source"] for c in copies}),
        }
    report = {"collected_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "model": "NX809J", "slot": slot, "modules": result,
              "scope": "Read-only sysfs and mounted-file evidence. Inventory locations are historical. Build IDs do not measure kernel memory."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
