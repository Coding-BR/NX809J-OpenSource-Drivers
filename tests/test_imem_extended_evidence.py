# SPDX-License-Identifier: GPL-2.0-only
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ImemExtendedEvidenceTests(unittest.TestCase):
    def test_extended_report_is_bound_to_candidate(self):
        report = json.loads((ROOT / "validation/zte-imem-info-extended-emulation.json").read_text())
        candidate = json.loads((ROOT / "validation/zte-imem-info-source-abi-candidate.json").read_text())
        self.assertTrue(report["extended"])
        self.assertEqual(report["cases"], 1896)
        self.assertEqual(report["differences"], [])
        for key in ("stock_sha256", "candidate_sha256"):
            self.assertEqual(report[key], candidate[key])
        self.assertFalse(candidate["device_test"])


if __name__ == "__main__":
    unittest.main()
