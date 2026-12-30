# SPDX-License-Identifier: GPL-2.0-only
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ZramBackingBoundaryReportTests(unittest.TestCase):
    def test_report_accounts_for_every_case(self):
        report = json.loads((ROOT / "validation/zram-backing-boundaries.json").read_text())
        counts = {name: 0 for name in ("match", "zero_page_guard", "unexpected")}
        for case in report["cases"].values():
            counts[case["classification"]] += 1
            if case["classification"] == "match":
                self.assertEqual(case["stock"], case["candidate"])
            elif case["classification"] == "zero_page_guard":
                self.assertLess(case["input"]["size"], 4096)
                self.assertEqual(case["candidate"]["return"], -22)
                self.assertIn(["close", "new"], case["candidate"]["events"])
        self.assertEqual(counts, report["counts"])
        self.assertEqual(sum(counts.values()), 48)
        self.assertEqual(counts["unexpected"], 0)
        self.assertFalse(report["device_test"])


if __name__ == "__main__":
    unittest.main()
