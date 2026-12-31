#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the pinned IPA sources, including the device-source override."""
import hashlib
import json
from pathlib import Path
import sys

PREFIX = "vendor/qcom/opensource/dataipa/"


def verify(root, manifest):
    for name, row in json.loads(manifest.read_text())["files"].items():
        if not name.startswith(PREFIX) or ".." in Path(name).parts:
            raise ValueError("Invalid source path: " + name)
        data = (root / name.removeprefix(PREFIX)).read_bytes()
        if hashlib.sha256(data).hexdigest() != row["sha256"]:
            raise ValueError("Source hash mismatch: " + name)
        blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        if blob != row["git_blob"]:
            raise ValueError("Git blob mismatch: " + name)


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
