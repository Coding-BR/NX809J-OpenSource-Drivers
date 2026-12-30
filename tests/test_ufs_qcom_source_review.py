# SPDX-License-Identifier: GPL-2.0-only
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-ufs-qcom-source-review"
sys.path.insert(0, str(ROOT / "tools"))


class UfsQcomSourceReviewTests(unittest.TestCase):
    def test_pinned_sources_and_adaptation(self):
        for entry in json.loads((REF / "sources.json").read_text()):
            self.assertTrue(entry["source_url"].startswith("https://raw.githubusercontent.com/"))
            self.assertIn(entry["revision"], entry["source_url"])
            self.assertEqual(hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest(),
                             entry["sha256"])
        spec = json.loads((REF / "adaptations.json").read_text())
        self.assertEqual(hashlib.sha256((ROOT / spec["excerpt_path"]).read_bytes()).hexdigest(),
                         spec["excerpt_sha256"])
        for entry in spec["functions"]:
            self.assertEqual(hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest(),
                             entry["sha256"])

    def test_report_matches_function_evidence(self):
        report = json.loads((ROOT / "validation/ufs-qcom-source-review-candidate.json").read_text())
        funcs = json.loads((ROOT / "validation/ufs-qcom-source-review-functions.json").read_text())
        shared = [v for v in funcs.values() if v["stock"] and v["candidate"]]
        self.assertEqual(len(shared), report["shared_function_count"])
        for key, field in (("raw_sha256", "raw_and_external_match_count"),
                           ("normalized_internal_calls_sha256", "normalized_and_external_match_count")):
            count = sum(v["stock"][key] == v["candidate"][key] and
                        v["stock"]["external_branches"] == v["candidate"]["external_branches"]
                        for v in shared)
            self.assertEqual(count, report[field])
        self.assertEqual(report["state"], "partial_diagnostic")
        self.assertFalse(report["device_test"])

    def test_affinity_adaptation(self):
        try:
            from review_ufs_qcom_source import apply_adaptation
        except ModuleNotFoundError as exc:
            if exc.name == "elftools":
                self.skipTest("pyelftools unavailable")
            raise
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            shutil.copyfile(REF / "files/ufs-qcom.c", path / "ufs-qcom.c")
            apply_adaptation(path)
            source = (path / "ufs-qcom.c").read_text()
            self.assertNotIn("ufs_qcom_set_sched_boost(", source)
            self.assertEqual(source.count("ufs_qcom_toggle_pri_affinity("), 4)


if __name__ == "__main__":
    unittest.main()
