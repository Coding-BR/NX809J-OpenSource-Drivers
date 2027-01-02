#!/usr/bin/env python3
"""Validate Android sparse-image framing without expanding the image."""
import os
import struct
import sys

with open(sys.argv[1], "rb") as image:
    header = image.read(28)
    if len(header) != 28:
        raise SystemExit("Truncated sparse header")
    magic, major, minor, file_header, chunk_header, block_size, blocks, chunks, checksum = struct.unpack("<IHHHHIIII", header)
    if magic != 0xED26FF3A or major != 1 or file_header < 28 or chunk_header < 12 or not block_size:
        raise SystemExit("Invalid sparse header")
    image.seek(file_header)
    count = 0
    types = {}
    for _ in range(chunks):
        header = image.read(chunk_header)
        if len(header) != chunk_header:
            raise SystemExit("Truncated chunk header")
        kind, reserved, size, total = struct.unpack_from("<HHII", header)
        expected = {0xCAC1: size * block_size, 0xCAC2: 4, 0xCAC3: 0, 0xCAC4: 4}
        if kind not in expected or total != chunk_header + expected[kind]:
            raise SystemExit("Invalid chunk")
        if kind == 0xCAC4 and size:
            raise SystemExit("Invalid CRC chunk")
        count += size
        types[hex(kind)] = types.get(hex(kind), 0) + 1
        image.seek(total - chunk_header, os.SEEK_CUR)
        if image.tell() > os.fstat(image.fileno()).st_size:
            raise SystemExit("Truncated chunk payload")
    if count != blocks or image.tell() != os.fstat(image.fileno()).st_size:
        raise SystemExit("Sparse size mismatch")
    print(f"Android sparse v{major}.{minor}: {blocks * block_size} logical bytes, {chunks} chunks, {types}")
