# SPDX-License-Identifier: GPL-2.0-only
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class QrtrReviewTests(unittest.TestCase):
    def test_sources_and_review(self):
        sources = json.loads((ROOT / "references/nx809j-qrtr-source-review/sources.json").read_text())
        for entry in sources:
            self.assertEqual(hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest(), entry["sha256"])
            self.assertEqual(entry["sha256"], entry["kernel_sha256"])
        report = json.loads((ROOT / "validation/qrtr-source-review/report.json").read_text())
        self.assertEqual(report["common_functions"], 54)
        self.assertEqual(len(report["raw_matches"]), 27)
        self.assertFalse(report["module_linked"])
        self.assertFalse(report["device_test"])
