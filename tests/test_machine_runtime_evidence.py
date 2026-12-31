# SPDX-License-Identifier: GPL-2.0-only
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from compare_machine_runtime import PATHS, canonical_bytes
from build_offline_progress_index import classify


class MachineRuntimeEvidenceTests(unittest.TestCase):
    def test_only_recorded_paths_are_normalized(self):
        for candidate, stock in PATHS.items():
            self.assertEqual(canonical_bytes(candidate.encode()), stock.encode())
            self.assertEqual(canonical_bytes((candidate + ".other").encode()),
                             (candidate + ".other").encode())
        self.assertEqual(canonical_bytes(bytes([255, 0])), bytes([255, 0]))

    def test_report_keeps_provider_limitations(self):
        summary = json.loads((ROOT / "validation/machine-dlkm-20261231-candidate.json").read_text())
        runtime = json.loads((ROOT / "validation/machine-dlkm-20261231-helpers/runtime.json").read_text())
        self.assertEqual(summary["candidate_sha256"], runtime["candidate_sha256"])
        self.assertTrue(runtime["normalized_match"])
        self.assertTrue(all(runtime["content_sections"].values()))
        self.assertTrue(all(runtime["relocation_sections"].values()))
        self.assertEqual(len(runtime["allocation_tag_line_differences"]), 8)
        self.assertEqual(classify(summary), "offline_match_with_partial_provider")
        self.assertFalse(summary["device_test"])
