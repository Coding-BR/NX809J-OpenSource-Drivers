#!/usr/bin/env python3
"""Verify the source adaptation against the recorded stock reason table."""
import argparse
import hashlib
import json
from pathlib import Path
from extract_reboot_reason_table import extract


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "manifest", "stock", "table", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    entry = json.loads(a.manifest.read_text())
    upstream = (a.root / entry["local_path"]).read_bytes()
    if hashlib.sha256(upstream).hexdigest() != entry["sha256"]:
        raise SystemExit("Upstream source hash mismatch")
    table = extract(a.stock)
    if table != json.loads(a.table.read_text()):
        raise SystemExit("Stock table differs from recorded evidence")
    text = upstream.decode()
    anchor = '\t{ "keys clear",\t\t\t0x06 },\n'
    if text.count(anchor) != 1 or table["entries"][5] != {"command": "keys clear", "reason": 6}:
        raise SystemExit("Unexpected source or table layout")
    additions = "".join(f'\t{{ "{e["command"]}",\t\t\t0x{e["reason"]:02x} }},\n'
                        for e in table["entries"][6:])
    text = text.replace(anchor, anchor + additions)
    if hashlib.sha256(text.encode()).hexdigest() != entry["candidate_sha256"]:
        raise SystemExit("Adapted source hash mismatch")
    candidate = a.root / "drivers/qcom-reboot-reason/qcom-reboot-reason.c"
    if candidate.read_bytes() != text.encode():
        raise SystemExit("Candidate source differs from verified adaptation")
    a.output.write_text(text)


if __name__ == "__main__":
    main()
