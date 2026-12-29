#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the pinned external checkout and the recorded local compatibility edits."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--reference", type=Path,
                   default=ROOT / "references/oneplus-sm8850-qcacld3-137c")
    args = p.parse_args()
    ref = args.reference.resolve()
    manifest = json.loads((ref / "manifest.json").read_text())
    def git(*a):
        return subprocess.check_output(["git", "-C", str(args.source), *a], text=True).strip()
    assert git("rev-parse", "HEAD") == manifest["revision"]
    assert sha(ref / "compatibility.patch") == manifest["patch_sha256"]
    for tree in manifest["trees"]:
        assert git("rev-parse", "HEAD:" + tree["path"]) == tree["git_tree"], tree["path"]
    for header in manifest["configuration"]["header_sources"]:
        assert sha(ROOT / header["path"]) == header["sha256"], header["path"]
    for header in manifest["configuration"].get("external_headers", []):
        assert sha(ROOT / header["path"]) == header["sha256"], header["path"]
    for row in manifest["modified_files"]:
        assert sha(args.source / row["path"]) == row["local_sha256"], row["path"]
    for row in manifest.get("reviewed_files", []):
        assert sha(args.source / row["path"]) == row["sha256"], row["path"]
    changed = set(git("diff", "--name-only").splitlines())
    assert changed == {r["path"] for r in manifest["modified_files"]}, changed
    print("Pinned source trees and compatibility edits verified.")


if __name__ == "__main__":
    main()
