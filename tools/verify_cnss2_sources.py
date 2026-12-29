#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the checked-in CNSS2 sources against their local source record."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
manifest = ROOT / "references/oneplus-sm8850-cnss2/manifest.json"


def main():
    rows = json.loads(manifest.read_text())
    seen = set()
    for row in rows:
        path = (ROOT / row["file"]).resolve()
        if not path.is_relative_to(ROOT) or path in seen:
            raise ValueError("Invalid or duplicate source path")
        seen.add(path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != row["local_sha256"]:
            raise ValueError("Source hash differs: " + row["file"])
    print(f"Verified {len(rows)} source records.")


if __name__ == "__main__":
    main()
