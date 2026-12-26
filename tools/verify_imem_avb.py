#!/usr/bin/env python3
"""Check that only vendor_dlkm's descriptor changed in a local AVB test pair."""
import argparse
from collections import Counter
import importlib.util
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--avbtool", type=Path, required=True)
    parser.add_argument("--previous-vbmeta", type=Path, required=True)
    parser.add_argument("--test-vbmeta", type=Path, required=True)
    parser.add_argument("--test-vendor", type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("avbtool", args.avbtool)
    avb = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = avb
    spec.loader.exec_module(avb)

    def parse(path):
        image = avb.ImageHandler(str(path), read_only=True)
        footer, header, descriptors, _ = avb.Avb()._parse_image(image)
        image.seek(footer.vbmeta_offset if footer else 0)
        blob = image.read(header.SIZE + header.authentication_data_block_size
                          + header.auxiliary_data_block_size)
        if not avb.verify_vbmeta_signature(header, blob):
            raise ValueError(f"Invalid signature: {path.name}")
        return header, descriptors, blob

    old_h, old, old_blob = parse(args.previous_vbmeta)
    new_h, new, new_blob = parse(args.test_vbmeta)
    _, vendor, _ = parse(args.test_vendor)
    for h in (old_h, new_h):
        if not h.algorithm_type or h.flags != 0:
            raise ValueError("Expected signed vbmeta with flags zero")
    def public_key(h, blob):
        start = h.SIZE + h.authentication_data_block_size + h.public_key_offset
        return blob[start:start + h.public_key_size]
    if public_key(old_h, old_blob) != public_key(new_h, new_blob):
        raise ValueError("VBMeta key changed")
    if (old_h.rollback_index, old_h.rollback_index_location) != (
            new_h.rollback_index, new_h.rollback_index_location):
        raise ValueError("Rollback settings changed")
    def is_vendor(d):
        return getattr(d, "partition_name", None) == "vendor_dlkm"
    def others(ds):
        return Counter(d.encode() for d in ds if not is_vendor(d))
    if others(old) != others(new):
        raise ValueError("A non-vendor_dlkm descriptor changed")
    old_v = [d for d in old if is_vendor(d)]
    new_v = [d for d in new if is_vendor(d)]
    image_v = [d for d in vendor if is_vendor(d)]
    if len(old_v) != 1 or len(new_v) != 1 or len(image_v) != 1:
        raise ValueError("Expected one vendor_dlkm descriptor per image")
    if new_v[0].encode() != image_v[0].encode():
        raise ValueError("VBMeta does not match vendor_dlkm")
    subprocess.run([sys.executable, str(args.avbtool), "verify_image",
                    "--image", str(args.test_vendor)], check=True)
    print(f"PASS signed vbmeta, same key and rollback settings, {sum(others(new).values())} unchanged descriptors")
    print("PASS vendor_dlkm descriptor and hashtree")


if __name__ == "__main__":
    main()
