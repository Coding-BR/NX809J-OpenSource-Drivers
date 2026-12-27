#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the selected source files against pinned Git blobs and SHA-256."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
records = json.loads((root / "references/nx809j-qcom-vadc-common/sources.json").read_text())
selected, = [r for r in records if r["role"] == "Selected source and headers"]
for kind in ("source", "header", "tm_header"):
    record = selected[kind]
    data = (root / record["local"]).read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if blob != record["git_blob"] or hashlib.sha256(data).hexdigest() != record["sha256"]:
        raise SystemExit("Source mismatch: " + record["local"])
print("Three pinned ADC source files verified.")
