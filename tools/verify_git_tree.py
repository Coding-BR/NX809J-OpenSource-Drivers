#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify an unpacked directory against a SHA-1 Git tree ID without modifying it."""
import argparse
import hashlib
import json
import os
import re
import stat
from pathlib import Path


def object_id(kind, data):
    return hashlib.sha1(kind + b" " + str(len(data)).encode() + b"\0" + data).digest()


def tree_id(root):
    counts = {"directories": 0, "files": 0, "symlinks": 0}

    def visit(path):
        entries = []
        with os.scandir(path) as children:
            for child in children:
                name = os.fsencode(child.name)
                info = child.stat(follow_symlinks=False)
                if stat.S_ISDIR(info.st_mode):
                    counts["directories"] += 1
                    mode, digest, key = b"40000", visit(child.path), name + b"/"
                elif stat.S_ISLNK(info.st_mode):
                    counts["symlinks"] += 1
                    mode, digest, key = b"120000", object_id(
                        b"blob", os.fsencode(os.readlink(child.path))), name
                elif stat.S_ISREG(info.st_mode):
                    counts["files"] += 1
                    mode = b"100755" if info.st_mode & 0o111 else b"100644"
                    key = name
                    h = hashlib.sha1(b"blob " + str(info.st_size).encode() + b"\0")
                    with open(child.path, "rb") as stream:
                        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                            h.update(chunk)
                        final = os.fstat(stream.fileno())
                    if (info.st_size, info.st_mtime_ns) != (final.st_size, final.st_mtime_ns):
                        raise ValueError("File changed during verification: " + child.path)
                    digest = h.digest()
                else:
                    raise ValueError("Unsupported file type: " + child.path)
                entries.append((key, mode + b" " + name + b"\0" + digest))
        return object_id(b"tree", b"".join(value for _, value in sorted(entries)))

    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Root must be a directory and not a symlink")
    return visit(root).hex(), counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--expected", required=True, help="40-character Git tree SHA-1")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-fA-F]{40}", args.expected):
        parser.error("expected must be a 40-character SHA-1")
    actual, counts = tree_id(args.directory)
    match = actual == args.expected.lower()
    print(json.dumps({"tree": actual, "expected": args.expected.lower(),
                      "match": match, **counts}, sort_keys=True))
    return 0 if match else 1


if __name__ == "__main__":
    raise SystemExit(main())
