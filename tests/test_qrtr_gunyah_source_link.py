#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the recorded QRTR Gunyah source-link evidence."""
import collections
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_offline_progress_index import classify


class SourceLinkEvidenceTest(unittest.TestCase):
    def test_evidence_and_limitations(self):
        v = ROOT / "validation"
        report = json.loads((v / "qrtr-gunyah-source-link-candidate.json").read_text())
        sources = json.loads((v / "qrtr-gunyah-source-link-sources.json").read_text())
        self.assertEqual(len(sources["symbols"]), report["import_versions"])
        owners = collections.Counter(row["owner"] for row in sources["symbols"].values())
        self.assertEqual(owners, {"vmlinux": 45, "gh_dbl": 5, "qrtr": 4,
                                  "gh_rm_drv": 3, "qcom-scm": 1})
        self.assertTrue(report["normalized_runtime_match"])
        self.assertFalse(report["device_installation"])
        self.assertTrue(report["provider_limitations"])
        self.assertEqual(classify(report), "offline_match_with_partial_provider")

    def test_kernel_manifest_has_unique_symbols(self):
        manifest = json.loads((ROOT / "references/nx809j-qrtr-source-review/gunyah-kernel-sources.json").read_text())
        symbols = [name for row in manifest.values() for name in row["symbols"]]
        self.assertEqual(len(symbols), len(set(symbols)))
        self.assertEqual(len(symbols), 45)
        for source, row in manifest.items():
            self.assertFalse(Path(source).is_absolute())
            self.assertRegex(row["sha256"], r"^[0-9a-f]{64}$")


if __name__ == "__main__":
    unittest.main()
