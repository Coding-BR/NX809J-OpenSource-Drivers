#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify pinned inputs for the system helper candidates."""
import argparse
import hashlib
import json
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--module", choices=("hung_task_enh", "qcom_ramdump"), required=True)
p.add_argument("--kernel", type=Path, required=True)
a = p.parse_args()
root = Path(__file__).resolve().parents[1]
m = json.loads((root / "references/nx809j-system-helpers/sources.json").read_text())

def verify(path, item):
    data = path.read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if blob != item["git_blob"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise SystemExit("Source mismatch: " + str(path))

for item in m["used"]:
    verify(root / item["path"], item)
index = 0 if a.module == "hung_task_enh" else 2
if (root / m["used"][index]["path"]).read_bytes() != (root / "drivers" / a.module / (a.module + ".c")).read_bytes():
    raise SystemExit("Implementation differs from pinned source")
if index == 0:
    for item in m["kernel_headers"]:
        verify(a.kernel / item["path"], item)
print("Pinned system helper sources verified.")
