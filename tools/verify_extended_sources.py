#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify pinned CoreSight and MPAM sources."""
import argparse
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
m = json.loads((root / "references/nx809j-extended/sources.json").read_text())
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--module", choices=m["modules"], required=True)
a = p.parse_args()
def verify(path, item):
    data = path.read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if blob != item["git_blob"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise SystemExit("Source mismatch: " + str(path))
for item in [*m["modules"].values(), *m["headers"]]:
    verify(root / item["path"], item)
item = m["modules"][a.module]
if (root / item["path"]).read_bytes() != (root / item["driver"] / item["source"]).read_bytes():
    raise SystemExit("Implementation differs from pinned source")
print("Pinned extended sources verified.")
