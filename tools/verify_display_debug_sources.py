#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify pinned display and diagnostic source inputs."""
import argparse
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "references/nx809j-display-debug/sources.json").read_text())
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--module", choices=manifest["modules"], required=True)
p.add_argument("--kernel", type=Path, required=True)
a = p.parse_args()

def verify(path, item):
    data = path.read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if blob != item["git_blob"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise SystemExit("Source mismatch: " + str(path))

for item in manifest["modules"].values():
    verify(root / item["path"], item)
item = manifest["modules"][a.module]
if (root / item["path"]).read_bytes() != (root / item["driver"] / item["source"]).read_bytes():
    raise SystemExit("Implementation differs from pinned source")
if a.module == "thermal_config":
    for item in manifest["kernel_headers"]:
        verify(a.kernel / item["path"], item)
print("Pinned display and diagnostic sources verified.")
