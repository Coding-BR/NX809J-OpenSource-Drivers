#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
import collections
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_offline_progress_index import classify


class SourceLinkTest(unittest.TestCase):
    def test_smd_sources_and_limitations(self):
        v = ROOT / "validation"
        report = json.loads((v / "qrtr-smd-source-link-candidate.json").read_text())
        sources = json.loads((v / "qrtr-smd-source-link-sources.json").read_text())
        owners = collections.Counter(row["owner"] for row in sources["symbols"].values())
        self.assertEqual(owners, {"vmlinux": 18, "qrtr": 4, "qcom_glink": 1})
        self.assertEqual(classify(report), "offline_match_with_partial_provider")
        self.assertFalse(report["device_installation"])
        self.assertTrue(report["provider_limitations"])
        glink = json.loads((v / "qcom-glink-source-link-report.json").read_text())
        self.assertFalse(glink["normalized_runtime_match"])
        self.assertEqual(glink["changed_functions"], ["qcom_glink_prepare_da_for_cpu"])
        self.assertEqual(glink["verified_exports"]["qcom_glink_is_wakeup"]["crc"],
                         sources["symbols"]["qcom_glink_is_wakeup"]["crc"])


if __name__ == "__main__":
    unittest.main()
