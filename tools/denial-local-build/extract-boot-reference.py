#!/usr/bin/env python3
"""Extract the EROFS tail from a local NX809J boot image for offline inspection."""
import pathlib
import shutil
import struct
import sys

source, destination = map(pathlib.Path, sys.argv[1:3])
with source.open('rb') as image:
    header = image.read(4096)
    assert header[:8] == b'ANDROID!'
    assert struct.unpack_from('<I', header, 40)[0] == 4
    kernel, ramdisk = struct.unpack_from('<II', header, 8)
    aligned = lambda n: (n + 4095) // 4096 * 4096
    start = 4096 + aligned(kernel) + aligned(ramdisk)
    image.seek(-64, 2)
    footer = image.read(64)
    assert footer[:4] == b'AVBf'
    end = struct.unpack_from('>Q', footer, 12)[0]
    assert end > start + 1028
    image.seek(start + 1024)
    assert image.read(4) == bytes.fromhex('e2e1f5e0'), 'no EROFS magic'
    image.seek(start)
    with destination.open('xb') as out:
        remaining = end - start
        while remaining:
            chunk = image.read(min(1024 * 1024, remaining))
            assert chunk, 'unexpected end of image'
            out.write(chunk)
            remaining -= len(chunk)
print(f'EROFS tail: offset={start}, bytes={end-start}')
