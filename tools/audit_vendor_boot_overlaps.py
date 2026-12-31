#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare vendor_boot ramdisk modules with the vendor_dlkm stock inventory."""
import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import struct

from vendor_boot_ramdisk import read, decompress, entries

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vendor-boot", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    with a.vendor_boot.open("rb") as f:
        f.seek(-64, 2)
        magic, major, minor, original, _, _, _ = struct.unpack(">4sIIQQQ28s", f.read(64))
    if magic != b"AVBf" or (major, minor) != (1, 0):
        raise ValueError("Expected AVB 1.0 footer")
    boot = read(a.vendor_boot, original)
    archive = decompress(boot.ramdisk)
    with (ROOT / "inventory/vendor_dlkm.csv").open(newline="") as f:
        vendor = {row["file"]: row["sha256"] for row in csv.DictReader(f)}
    def archive_file(name):
        found = [e for e in entries(archive) if e.name == "lib/modules/" + name]
        if len(found) != 1:
            raise ValueError("Expected one " + name)
        e = found[0]
        return archive[e.start:e.end].decode("utf-8")

    load = [Path(line.strip()).name for line in archive_file("modules.load").splitlines()
            if line.strip() and not line.lstrip().startswith("#")]
    dependencies = defaultdict(set)
    for line in archive_file("modules.dep").splitlines():
        if not line.strip():
            continue
        name, sep, deps = line.partition(":")
        if not sep:
            raise ValueError("Malformed modules.dep")
        dependencies[Path(name).name].update(Path(d).name for d in deps.split())
    reachable = set(load)
    todo = list(load)
    while todo:
        for dep in dependencies[todo.pop()]:
            if dep not in reachable:
                reachable.add(dep)
                todo.append(dep)
    modules = []
    for entry in entries(archive):
        if not entry.name.startswith("lib/modules/") or not entry.name.endswith(".ko"):
            continue
        name = entry.name.removeprefix("lib/modules/")
        digest = hashlib.sha256(archive[entry.start:entry.end]).hexdigest()
        modules.append({"path": entry.name, "sha256": digest,
                        "vendor_dlkm_sha256": vendor.get(name),
                        "modules_load_lines": [i for i, n in enumerate(load, 1) if n == name],
                        "reachable_via_modules_dep": name in reachable})
    overlap = [m for m in modules if m["vendor_dlkm_sha256"] is not None]
    result = {"scope": "Exact archive and inventory filenames. Loaded origin is not established by this comparison.",
              "ramdisk_module_count": len(modules), "modules_load_entries": len(load),
              "overlap_reachable_from_load_count": sum(m["reachable_via_modules_dep"] for m in overlap),
              "dependency_limit": "Only modules.dep is traversed. Soft dependencies and runtime requests are excluded.",
              "vendor_dlkm_overlap_count": len(overlap),
              "identical_overlap_count": sum(m["sha256"] == m["vendor_dlkm_sha256"] for m in overlap),
              "overlaps": sorted(overlap, key=lambda m: m["path"])}
    with a.output.open("x") as f:
        json.dump(result, f, indent=2)
        f.write("\n")
    print("Ramdisk modules", len(modules), "overlaps", len(overlap),
          "identical", result["identical_overlap_count"])


if __name__ == "__main__":
    main()
