#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Prepare a read-only-input module union from verified vendor_dlkm and vendor_boot."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import tempfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def cpio_entries(data):
    """Read newc archives without extracting paths from the archive."""
    offset = 0
    while offset < len(data):
        while offset < len(data) and data[offset] == 0:
            offset += 1
        if offset == len(data):
            break
        if data[offset:offset + 6] not in (b"070701", b"070702"):
            raise ValueError(f"Invalid newc header at {offset}")
        header = data[offset:offset + 110]
        fields = [int(header[i:i + 8], 16) for i in range(6, 110, 8)]
        size, namesize, checksum = fields[6], fields[11], fields[12]
        if not namesize or offset + 110 + namesize > len(data):
            raise ValueError("Invalid newc name")
        name = data[offset + 110:offset + 110 + namesize]
        if name[-1:] != b"\0":
            raise ValueError("Unterminated newc name")
        start = (offset + 110 + namesize + 3) & ~3
        end = start + size
        if end > len(data):
            raise ValueError("Truncated newc entry")
        content = data[start:end]
        if header[:6] == b"070702" and sum(content) & 0xffffffff != checksum:
            raise ValueError("Invalid newc checksum")
        yield name[:-1].decode("utf-8", "strict"), fields[1], content
        offset = (end + 3) & ~3


def ramdisk_fragments(image):
    fmt = "<8s5I2048sI16sIIQ4I"
    size = struct.calcsize(fmt)
    if len(image) < size:
        raise ValueError("Short vendor_boot header")
    h = struct.unpack_from(fmt, image)
    if h[0] != b"VNDRBOOT" or h[1] != 4 or h[2] < 512 or h[2] & (h[2] - 1):
        raise ValueError("Expected a v4 vendor_boot image")
    page = h[2]
    align = lambda n: (n + page - 1) // page * page
    start = align(h[9])
    table_start = start + align(h[5]) + align(h[10])
    table_size, count, stride = h[12:15]
    if h[9] < size or stride < 108 or count * stride > table_size or table_start + table_size > len(image):
        raise ValueError("Invalid vendor ramdisk table")
    for i in range(count):
        length, offset, _ = struct.unpack_from("<III", image, table_start + i * stride)
        if offset + length > h[5]:
            raise ValueError("Invalid vendor ramdisk fragment")
        fragment = image[start + offset:start + offset + length]
        if fragment.startswith((bytes.fromhex("02214c18"), bytes.fromhex("04224d18"))):
            fragment = subprocess.run(["lz4", "-dc"], input=fragment, capture_output=True,
                                      check=True).stdout
        elif not fragment.startswith((b"070701", b"070702")):
            raise ValueError("Unsupported vendor ramdisk compression")
        yield fragment


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vendor-dlkm", type=Path, required=True)
    p.add_argument("--vendor-boot-image", type=Path, required=True)
    p.add_argument("--image-sha256", required=True)
    p.add_argument("--inventory", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    expected = {}
    for filename in ("vendor_dlkm.csv", "vendor_boot_only.csv"):
        with (a.inventory / filename).open(newline="") as stream:
            for row in csv.DictReader(stream):
                name = row["file"]
                if Path(name).name != name or name in expected:
                    raise ValueError("Invalid or duplicate inventory entry: " + name)
                expected[name] = (row["sha256"], filename)
    image = a.vendor_boot_image.read_bytes()
    if digest(image) != a.image_sha256.lower():
        raise ValueError("vendor_boot image hash mismatch")
    if a.output.exists():
        raise FileExistsError(a.output)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=a.output.parent) as tmp:
        stage = Path(tmp) / "union"
        stage.mkdir()
        records = {}
        for name, (wanted, origin) in expected.items():
            if origin != "vendor_dlkm.csv":
                continue
            source = (a.vendor_dlkm / name).resolve()
            if digest(source.read_bytes()) != wanted:
                raise ValueError("vendor_dlkm hash mismatch: " + name)
            (stage / name).symlink_to(source)
            records[name] = {"sha256": wanted, "origin": "vendor_dlkm"}
        for fragment in ramdisk_fragments(image):
            for path, mode, data in cpio_entries(fragment):
                name = Path(path).name
                if name not in expected or expected[name][1] != "vendor_boot_only.csv":
                    continue
                if mode & 0o170000 != 0o100000 or digest(data) != expected[name][0]:
                    raise ValueError("vendor_boot entry mismatch: " + name)
                if name in records:
                    raise ValueError("Duplicate vendor_boot module: " + name)
                (stage / name).write_bytes(data)
                records[name] = {"sha256": expected[name][0], "origin": "vendor_boot", "archive_path": path}
        if set(records) != set(expected):
            raise ValueError("Missing modules: " + ", ".join(sorted(set(expected) - set(records))))
        (stage / "stock-union-manifest.json").write_text(json.dumps(
            {"vendor_boot_sha256": a.image_sha256.lower(), "modules": records},
            indent=2, sort_keys=True) + "\n")
        stage.rename(a.output)
    print(f"Verified {len(records)} modules in {a.output}")


if __name__ == "__main__":
    main()
