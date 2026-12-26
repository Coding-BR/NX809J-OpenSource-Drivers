#!/usr/bin/env python3
"""Compare inode ownership, mode and xattrs for paths in a local extracted tree."""
import argparse
from pathlib import Path
import re
import struct
import subprocess


def metadata(image, dump, paths):
    data = image.read_bytes()
    sb = 1024
    if struct.unpack_from("<I", data, sb)[0] != 0xe0f5e1e2:
        raise ValueError("Expected raw EROFS image")
    block = 1 << data[sb + 12]
    meta, xbase = struct.unpack_from("<II", data, sb + 40)

    def entry(pos):
        name_len, index, size = struct.unpack_from("<BBH", data, pos)
        end = pos + 4 + name_len + size
        if end > len(data):
            raise ValueError("Invalid xattr")
        return (index, data[pos + 4:end]), (end + 3) & ~3

    out = {}
    for path in paths:
        result = subprocess.check_output(
            [str(dump), "--path=" + path, str(image)], text=True)
        match = re.search(r"NID:\s*(\d+)", result)
        if not match:
            raise ValueError(f"Cannot locate {path}")
        pos = meta * block + int(match.group(1)) * 32
        fmt, icount, mode = struct.unpack_from("<HHH", data, pos)
        extended = fmt & 1
        inode_size = 64 if extended else 32
        uid, gid = struct.unpack_from("<II" if extended else "<HH", data, pos + 24)
        attrs = []
        if icount:
            start = pos + inode_size
            end = start + 12 + 4 * (icount - 1)
            count = data[start + 4]
            cursor = start + 12
            for _ in range(count):
                shared_id = struct.unpack_from("<I", data, cursor)[0]
                attr, _ = entry(xbase * block + shared_id * 4)
                attrs.append(attr)
                cursor += 4
            while cursor < end:
                attr, cursor = entry(cursor)
                attrs.append(attr)
            if cursor != end:
                raise ValueError(f"Invalid xattr length for {path}")
        out[path] = (mode, uid, gid, sorted(attrs))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("previous", "test", "tree", "dump"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    paths = ["/"] + ["/" + str(p.relative_to(args.tree)) for p in args.tree.rglob("*")]
    old = metadata(args.previous, args.dump, paths)
    new = metadata(args.test, args.dump, paths)
    changed = [p for p in paths if old[p] != new[p]]
    if changed:
        raise SystemExit("Metadata differs: " + ", ".join(changed[:20]))
    print(f"PASS {len(paths)} paths have identical mode, UID, GID and xattrs")


if __name__ == "__main__":
    main()
