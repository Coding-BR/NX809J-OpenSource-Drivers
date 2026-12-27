#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify pinned GLINK sources and the unmodified implementation."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "references/nx809j-qcom-glink-smem/sources.json").read_text())
for item in manifest["used"]:
    data = (root / item["path"]).read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if blob != item["git_blob"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise SystemExit("Source mismatch: " + item["path"])
if (root / manifest["used"][0]["path"]).read_bytes() != (root / "drivers/qcom_glink_smem/qcom_glink_smem.c").read_bytes():
    raise SystemExit("Implementation differs from pinned source")
print("GLINK sources verified.")
