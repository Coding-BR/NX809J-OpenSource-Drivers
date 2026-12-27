#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the pinned CPUSS statistics source and telemetry header."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "references/nx809j-qcom-cpuss-sleep-stats-v4/sources.json").read_text())
for item in manifest["selected"]["files"]:
    data = (root / item["path"]).read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if blob != item["git_blob"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise SystemExit("Source mismatch: " + item["path"])
print("Two pinned CPUSS source files verified.")
