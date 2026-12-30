# SPDX-License-Identifier: GPL-2.0-only
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class KgslNubiaReviewTests(unittest.TestCase):
    def test_source_hashes_and_evidence_scope(self):
        manifest = json.loads((ROOT / "references/nx809j-kgsl-nubia/sources.json").read_text())
        self.assertEqual(manifest["revision"], "efee6f411184886b0fbdaf63fc9db36b3ed96036")
        for entry in manifest["files"]:
            self.assertEqual(hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest(), entry["sha256"])
        report = json.loads((ROOT / "validation/kgsl-summary.json").read_text())
        self.assertEqual(report["source_revision"], manifest["revision"])
        self.assertLessEqual(report["raw_matching_symbols"], report["candidate_symbols"])
        self.assertFalse(report["module_linked"])
        self.assertFalse(report["device_test"])

    def test_hfi_profile_remains_partial(self):
        report = json.loads((ROOT / "validation/kgsl-hfi-v2-profile.json").read_text())
        self.assertGreater(report["raw_matching_symbols"], report["baseline_raw_matching_symbols"])
        self.assertFalse(report["module_linked"])
        self.assertFalse(report["device_test"])
