#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Inventory module files from read-only device snapshots and active boot images."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile

from prepare_verified_stock_union import cpio_entries, ramdisk_fragments

MODULE = re.compile(r"\.ko(?:\.(?:gz|xz|zst))?$")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def boot_ramdisk(data):
    if data[:8] != b"ANDROID!" or struct.unpack_from("<I", data, 40)[0] != 4:
        raise ValueError("Expected Android boot header v4")
    kernel, size = struct.unpack_from("<II", data, 8)
    offset = 4096 + ((kernel + 4095) // 4096) * 4096
    if offset + size > len(data):
        raise ValueError("Truncated boot ramdisk")
    fragment = data[offset:offset + size]
    if not fragment:
        return
    if fragment.startswith((bytes.fromhex("02214c18"), bytes.fromhex("04224d18"))):
        fragment = subprocess.run(["lz4", "-dc"], input=fragment,
                                  capture_output=True, check=True).stdout
    elif fragment.startswith(b"\x1f\x8b"):
        fragment = gzip.decompress(fragment)
    elif not fragment.startswith((b"070701", b"070702")):
        raise ValueError("Unsupported boot ramdisk compression")
    yield fragment


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--images-dir", type=Path, required=True)
    p.add_argument("--mounted-hashes", type=Path, required=True)
    p.add_argument("--proc-modules", type=Path, required=True)
    p.add_argument("--tree", action="append", required=True,
                   help="Device mount prefix and extracted local root, separated by =")
    p.add_argument("--vendor-dlkm-sha256", required=True)
    p.add_argument("--collected-at", required=True, help="UTC completion time of the device snapshot")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    trees = dict(item.split("=", 1) for item in args.tree)
    if not all(k.startswith("/") and not k.endswith("/") for k in trees):
        raise ValueError("Invalid tree prefix")
    copies = defaultdict(list)
    cache = {}
    source_counts = Counter()

    with tempfile.TemporaryDirectory() as temporary:
        temp = Path(temporary)

        def add(source, path, content, local=None):
            digest = sha(content)
            if digest not in cache:
                if local is None:
                    local = temp / (digest + ".ko")
                    local.write_bytes(content)
                name = subprocess.check_output(["modinfo", "-F", "name", str(local)],
                                               text=True).strip().replace("-", "_")
                if not re.fullmatch(r"[A-Za-z0-9_]+", name):
                    raise ValueError("Invalid ELF module name: " + path)
                cache[digest] = name
            copies[cache[digest]].append({"source": source, "path": path, "sha256": digest})
            source_counts[source] += 1

        for line in args.mounted_hashes.read_text().splitlines():
            match = re.fullmatch(r"([0-9a-f]{64})\s+(/\S+)", line)
            if not match:
                raise ValueError("Invalid mounted hash record")
            wanted, path = match.groups()
            roots = [k for k in trees if path.startswith(k + "/")]
            if len(roots) != 1 or not MODULE.search(path):
                raise ValueError("Unknown mounted module: " + path)
            root = roots[0]
            local = Path(trees[root]) / path[len(root) + 1:]
            content = local.read_bytes()
            if sha(content) != wanted:
                raise ValueError("Mounted file hash mismatch: " + path)
            add(root.lstrip("/"), path, content, local)

        image_hashes = {"vendor_dlkm_a": args.vendor_dlkm_sha256}
        if not re.fullmatch(r"[0-9a-f]{64}", args.vendor_dlkm_sha256):
            raise ValueError("Invalid vendor_dlkm hash")
        for source in ("vendor_boot", "boot", "init_boot", "system_dlkm"):
            image = (args.images_dir / (source + "_a.img")).read_bytes()
            image_hashes[source + "_a"] = sha(image)
            if source == "system_dlkm":
                continue
            fragments = ramdisk_fragments(image) if source == "vendor_boot" else boot_ramdisk(image)
            for index, fragment in enumerate(fragments):
                for path, mode, content in cpio_entries(fragment):
                    if MODULE.search(path) and mode & 0o170000 == 0o100000:
                        add(source, f"fragment:{index}/{path}", content)

    loaded = {line.split()[0].replace("-", "_")
              for line in args.proc_modules.read_text().splitlines() if line.split()}
    files = set(copies)
    report = {
        "model": "NX809J",
        "slot": "_a",
        "collection_completed_at_utc": args.collected_at,
        "scope": "Active slot A boot images and files on mounted device partitions",
        "excluded": ["Built-in kernel drivers", "Inactive slot and unused storage",
                     "Runtime memory comparison of loaded modules"],
        "image_sha256": image_hashes,
        "counts": {
            "module_file_entries": sum(source_counts.values()),
            "unique_module_names": len(files),
            "unique_file_sha256": len(cache),
            "loaded_module_names": len(loaded),
            "loaded_names_with_file": len(loaded & files),
            "loaded_names_without_file": len(loaded - files),
            "file_names_not_loaded": len(files - loaded),
        },
        "file_entries_by_source": dict(sorted(source_counts.items())),
        "loaded_without_file": sorted(loaded - files),
        "file_names_not_loaded": sorted(files - loaded),
        "modules": {name: {"loaded": name in loaded, "copies": copies[name]}
                    for name in sorted(files)},
    }
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report["counts"], indent=2))


if __name__ == "__main__":
    main()
