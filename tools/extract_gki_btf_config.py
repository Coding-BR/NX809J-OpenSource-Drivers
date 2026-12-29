#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Extract embedded BTF and IKCONFIG from an uncompressed ARM64 kernel image."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import struct


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("output", type=Path, help="New output directory")
    args = parser.parse_args()
    image = args.image.read_bytes()
    if image[0x38:0x3c] != b"ARM\x64":
        raise SystemExit("Expected an uncompressed ARM64 kernel image")
    candidates = []
    pos = 0
    while (pos := image.find(b"\x9f\xeb\x01\x00", pos)) >= 0:
        if pos + 24 <= len(image):
            _, _, _, header, type_off, type_len, str_off, str_len = struct.unpack_from(
                "<HBBIIIII", image, pos)
            end = pos + header + str_off + str_len
            if (header == 24 and type_off == 0 and 0 < type_len < 30_000_000
                    and str_off == type_len and 0 < str_len < 30_000_000
                    and end <= len(image) and image[pos + header + str_off] == 0):
                candidates.append(image[pos:end])
        pos += 4
    if len(candidates) != 1:
        raise SystemExit(f"Expected one BTF section, found {len(candidates)}")
    start = image.find(b"IKCFG_ST")
    end = image.find(b"IKCFG_ED", start + 8)
    if start < 0 or end < 0:
        raise SystemExit("Embedded IKCONFIG not found")
    config = gzip.decompress(image[start + 8:end])
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "vmlinux.btf").write_bytes(candidates[0])
    (args.output / "kernel.config").write_bytes(config)
    digest = lambda data: hashlib.sha256(data).hexdigest()
    (args.output / "manifest.json").write_text(json.dumps({
        "image_sha256": digest(image), "btf_sha256": digest(candidates[0]),
        "config_sha256": digest(config)}, indent=2) + "\n")


if __name__ == "__main__":
    main()
