# SPDX-License-Identifier: GPL-2.0-only
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "validation/llcc-qcom-20261231"


class LlccSourceReview(unittest.TestCase):
    def test_source_and_runtime_evidence(self):
        report = json.loads((EVIDENCE / "report.json").read_text())
        kernel = json.loads((EVIDENCE / "kernel-crcs.json").read_text())
        runtime = json.loads((EVIDENCE / "runtime.json").read_text())
        repeat = json.loads((EVIDENCE / "repeat-runtime.json").read_text())
        self.assertEqual(kernel["matching_symbols"], report["source_kernel_imports"])
        self.assertEqual(kernel["mismatches"], [])
        self.assertEqual(report["source_kernel_imports"], 27)
        self.assertEqual(report["matching_exports"], report["export_count"])
        self.assertEqual(report["export_differences"], {})
        self.assertEqual(report["matching_raw_functions"], report["function_count"])
        self.assertEqual(report["shared_kcfi_tags"], 14)
        self.assertEqual(report["kcfi_differences"], {})
        self.assertEqual(report["stock_only_kcfi"] + report["candidate_only_kcfi"], [])
        self.assertTrue(report["normalized_runtime_match"])
        self.assertTrue(runtime["object_normalized_match"])
        self.assertTrue(repeat["object_normalized_match"])
        self.assertEqual(report["candidate_sha256"], runtime["candidate_sha256"])
        self.assertFalse(report["device_test"])
        self.assertFalse(report["signed"])


if __name__ == "__main__":
    unittest.main()
