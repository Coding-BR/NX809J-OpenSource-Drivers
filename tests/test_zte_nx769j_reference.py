#!/usr/bin/env python3
"""Verify preserved NX769J reference files against the ZTE archive manifest."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1] / "references/zte-nx769j"


class NX769JReference(unittest.TestCase):
    def test_sources(self):
        official = json.loads((ROOT / "official.json").read_text())
        expected = {row["name"]: row for row in official["files"]}
        manifest = json.loads((ROOT / "source.json").read_text())
        self.assertEqual(manifest["official_archive_sha256"], official["tarball_sha256"])
        self.assertEqual(len(manifest["files"]), 7)
        for row in manifest["files"]:
            data = (ROOT / "source" / row["path"]).read_bytes()
            original = expected["kernel_platform/msm-kernel/" + row["path"]]
            self.assertTrue(original["same_as_mirror"])
            self.assertEqual(hashlib.sha256(data).hexdigest(), row["sha256"])
            self.assertEqual(row["sha256"], original["sha256"])
            self.assertEqual(len(data), original["size"])


if __name__ == "__main__":
    unittest.main()
