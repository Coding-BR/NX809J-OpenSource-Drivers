#!/usr/bin/env python3
"""Verify pinned local RMNET sources and shared build headers."""
from pathlib import Path
import hashlib
import json

root = Path(__file__).resolve().parents[1]
reference = root / "references/nx809j-rmnet-core"
sources = json.loads((reference / "sources.json").read_text())
dependencies = json.loads((reference / "build-dependencies.json").read_text())
for row in sources + dependencies:
    expected = row.get("local_sha256", row.get("sha256"))
    actual = hashlib.sha256((root / row["path"]).read_bytes()).hexdigest()
    if actual != expected:
        raise SystemExit("Hash mismatch: " + row["path"])
print(f"Verified {len(sources)} source files and {len(dependencies)} shared headers")
