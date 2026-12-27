#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify source and header hashes for offline QCOM candidates."""
import argparse
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
m = json.loads((root / "references/nx809j-offline-qcom-batch/sources.json").read_text())
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--module", choices=m["modules"], required=True)
a = p.parse_args()
for item in [*m["modules"].values(), *m["headers"]]:
    data = (root / item["path"]).read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if blob != item["git_blob"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise SystemExit("Source mismatch: " + item["path"])
item = m["modules"][a.module]
expected = (root / item["path"]).read_bytes()
for old, new in item.get("replacements", []):
    old, new = old.encode(), new.encode()
    if expected.count(old) != 1:
        raise SystemExit("Source replacement is ambiguous")
    expected = expected.replace(old, new)
if expected != (root / item["driver"] / item["source"]).read_bytes():
    raise SystemExit("Implementation differs from pinned source and recorded replacements")
print("Pinned QCOM batch sources verified.")
