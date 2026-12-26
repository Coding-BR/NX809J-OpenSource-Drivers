#!/usr/bin/env python3
"""Extract the raw kernel from a local Android boot image v3 or v4."""
import argparse
import hashlib
from pathlib import Path
import struct


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--boot", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw = args.boot.read_bytes()
    if raw[:8] != b"ANDROID!" or len(raw) < 4096:
        raise SystemExit("Invalid Android boot image")
    version = struct.unpack_from("<I", raw, 40)[0]
    size = struct.unpack_from("<I", raw, 8)[0]
    if version not in (3, 4) or not size or 4096 + size > len(raw):
        raise SystemExit("Expected a valid boot header v3 or v4")
    kernel = raw[4096:4096 + size]
    with args.output.open("xb") as output:
        output.write(kernel)
    print("boot_sha256", hashlib.sha256(raw).hexdigest())
    print("kernel_sha256", hashlib.sha256(kernel).hexdigest())


if __name__ == "__main__":
    main()
