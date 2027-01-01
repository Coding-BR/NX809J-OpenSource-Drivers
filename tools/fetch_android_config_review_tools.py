#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Fetch pinned Android review tools into a new directory. No device access."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import tarfile
import urllib.request

MANIFEST = Path(__file__).resolve().parents[1] / "references/android-kernel-config-tools/manifest.json"


def git_object(kind, data):
    return hashlib.sha1(f"{kind} {len(data)}\0".encode() + data).digest()


def git_tree(path):
    entries = []
    for item in path.iterdir():
        if item.is_symlink():
            mode, digest = "120000", git_object("blob", os.readlink(item).encode())
        elif item.is_dir():
            mode, digest = "40000", git_tree(item)
        else:
            mode = "100755" if item.stat().st_mode & 0o111 else "100644"
            digest = git_object("blob", item.read_bytes())
        name = item.name.encode()
        order = name + (b"/" if mode == "40000" else b"")
        entries.append((order, mode.encode() + b" " + name + b"\0" + digest))
    return git_object("tree", b"".join(value for _, value in sorted(entries)))


def fetch_file(url, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=120) as response, path.open("wb") as output:
        remainder = b""
        while chunk := response.read(1024 * 1024):
            chunk = remainder + chunk
            end = len(chunk) // 4 * 4
            output.write(base64.b64decode(chunk[:end]))
            remainder = chunk[end:]
        if remainder:
            output.write(base64.b64decode(remainder))


def verify_blob(path, row):
    size = path.stat().st_size
    git_hash = hashlib.sha1(f"blob {size}\0".encode())
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            git_hash.update(chunk)
            sha.update(chunk)
    if git_hash.hexdigest() != row["git_blob_sha1"] or sha.hexdigest() != row["sha256"]:
        raise ValueError(f"Blob hash mismatch: {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New directory, about 350 MB")
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text())
    args.output.mkdir(parents=True, exist_ok=False)
    base = "https://android.googlesource.com/"
    for row in manifest["files"]:
        repo = manifest["repos"][row["repo"]]
        url = f'{base}{repo["repository"]}/+/{repo["revision"]}/{row["path"]}?format=TEXT'
        path = args.output / row["repo"] / row["path"]
        fetch_file(url, path)
        verify_blob(path, row)
        if row["executable"]:
            path.chmod(0o755)
        print(f"Verified {row['repo']}/{row['path']}", flush=True)
    for row in manifest["archives"]:
        url = f'{base}{row["repository"]}/+archive/{row["revision"]}/{row["path"]}.tar.gz'
        target = args.output / row["destination"]
        target.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url, timeout=120) as response, tarfile.open(
                fileobj=response, mode="r|gz") as archive:
            archive.extractall(target, filter="data")
        if git_tree(target).hex() != row["git_tree_sha1"]:
            raise ValueError(f"Git tree mismatch: {target}")
        print(f"Verified {row['destination']}", flush=True)


if __name__ == "__main__":
    main()
