#!/usr/bin/env python3
"""Compare Android sparse chunks against the original raw image."""
import hashlib
import os
import struct
import sys

sparse, raw = sys.argv[1:3]
digest = hashlib.sha256()
with open(sparse, "rb") as s, open(raw, "rb") as r:
    h = s.read(28)
    magic, major, minor, fh, ch, block, blocks, chunks, crc = struct.unpack("<IHHHHIIII", h)
    if magic != 0xED26FF3A or major != 1 or fh < 28 or ch < 12 or not block:
        raise SystemExit("Invalid sparse header")
    s.seek(fh)
    for _ in range(chunks):
        h = s.read(ch)
        kind, reserved, count, total = struct.unpack_from("<HHII", h)
        n = count * block
        expected = {0xCAC1: n, 0xCAC2: 4, 0xCAC3: 0, 0xCAC4: 4}
        if kind not in expected or total != ch + expected[kind]:
            raise SystemExit("Invalid chunk header")
        fill = s.read(4) if kind in (0xCAC2, 0xCAC4) else b"\0" * 4
        if len(fill) != 4:
            raise SystemExit("Truncated fill")
        while n:
            size = min(n, 4 * 1024 * 1024)
            data = s.read(size) if kind == 0xCAC1 else (fill * ((size + 3) // 4))[:size]
            original = r.read(size)
            if len(data) != size or data != original:
                raise SystemExit("Sparse and raw images differ")
            digest.update(original)
            n -= size
    if r.read(1) or s.read(1) or r.tell() != blocks * block:
        raise SystemExit("Image size mismatch")
print("Sparse matches raw; logical SHA256:", digest.hexdigest())
