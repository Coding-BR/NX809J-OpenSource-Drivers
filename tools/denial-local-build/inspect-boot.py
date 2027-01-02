#!/usr/bin/env python3
"""Read Android boot headers and AVB footer without modifying images."""
import hashlib
import json
import pathlib
import struct
import sys


def inspect(path):
    digest = hashlib.sha256()
    with path.open('rb') as image:
        header = image.read(4096)
        digest.update(header)
        for chunk in iter(lambda: image.read(1024 * 1024), b''):
            digest.update(chunk)
        size = image.tell()
        image.seek(max(0, size - 64))
        footer = image.read(64)
    result = {'file': path.name, 'bytes': size, 'sha256': digest.hexdigest()}
    if header[:8] == b'ANDROID!' and len(header) >= 44:
        result.update(header_version=struct.unpack_from('<I', header, 40)[0],
                      kernel_bytes=struct.unpack_from('<I', header, 8)[0],
                      ramdisk_bytes=struct.unpack_from('<I', header, 12)[0])
    else:
        result['header'] = 'unrecognized'
    result['avb_footer'] = footer[:4] == b'AVBf'
    return result


if __name__ == '__main__':
    print(json.dumps([inspect(pathlib.Path(p)) for p in sys.argv[1:]], indent=2))
