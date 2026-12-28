#!/usr/bin/env python3
"""Verify the pinned public memshare files."""
import hashlib
import json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "references/nx809j-msm-memshare/sources.json").read_text())
for item in manifest:
    if hashlib.sha256((root / item["path"]).read_bytes()).hexdigest() != item["sha256"]:
        raise SystemExit("Source mismatch: " + item["path"])
print(f"{len(manifest)} pinned source files verified.")
