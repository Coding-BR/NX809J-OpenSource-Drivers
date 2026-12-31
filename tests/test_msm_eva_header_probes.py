"""Check pinned probe provenance without downloading or building."""
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class EvaHeaderProbePlanTest(unittest.TestCase):
    def test_pins_and_report(self):
        plan = json.loads((ROOT / "references/nx809j-msm-eva-header-probes.json").read_text())
        report = json.loads((ROOT / "validation/msm-eva-header-revision-probes.json").read_text())
        baseline = ROOT / "variants/nx809j-msm-eva-port/msm/eva/msm_cvp_internal.h"
        self.assertEqual(report["trials"][0]["header_sha256"], hashlib.sha256(baseline.read_bytes()).hexdigest())
        pinned = {item["revision"]: item for item in plan["headers"]}
        for trial in report["trials"][1:]:
            item = pinned[trial["revision"]]
            self.assertTrue(item["probe"])
            self.assertEqual(item["sha256"], trial["header_sha256"])
            self.assertEqual(item["url"], trial["url"])
            self.assertEqual(trial["matches_stock"], trial["crc"] == report["stock_crc"])
