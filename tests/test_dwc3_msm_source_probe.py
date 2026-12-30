import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-dwc3-msm-source-probe"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Dwc3MsmSourceProbeTests(unittest.TestCase):
    def test_pinned_sources_and_patch(self):
        for entry in json.loads((REF / "sources.json").read_text()):
            self.assertEqual(sha(REF / entry["path"]), entry["sha256"])
            self.assertTrue(entry["url"].endswith(".c") or entry["url"].endswith(".h"))
            self.assertIn(entry["revision"], entry["url"])
        inputs = json.loads((REF / "build-inputs.json").read_text())
        self.assertEqual(sha(REF / "nx809j-online-control.patch"), inputs["online_patch_sha256"])

    def test_reports_match_function_evidence(self):
        for variant in ("oneplus", "lineage", "zte-online"):
            folder = ROOT / "validation/dwc3-msm-source-probe" / variant
            report = json.loads((folder / "report.json").read_text())
            functions = json.loads((folder / "functions.json").read_text())
            shared = [v for v in functions.values() if v["stock"] and v["candidate"]]
            self.assertEqual(len(shared), report["shared_functions"])
            for field, key in (("raw_sha256", "raw_and_external_branch_matches"),
                               ("normalized_internal_calls_sha256", "normalized_and_external_branch_matches")):
                self.assertEqual(sum(v["stock"][field] == v["candidate"][field]
                                     and v["direct_external_branches_match"] for v in shared),
                                 report[key])
            kcfi = json.loads((folder / "kcfi.json").read_text())
            self.assertEqual(kcfi["shared_tag_count"], report["shared_kcfi_tags"])
            self.assertEqual(kcfi["differences"], report["kcfi_differences"])
            self.assertFalse(report["module_built"])
            self.assertFalse(report["device_test"])

    def test_online_patch_is_still_partial(self):
        report = json.loads((ROOT / "validation/dwc3-msm-source-probe/zte-online/report.json").read_text())
        self.assertEqual(report["shared_functions"], report["stock_functions"])
        self.assertEqual(report["stock_only_undefined_names"], [])
        self.assertIn("class_destroy", report["candidate_only_undefined_names"])
        self.assertLess(report["normalized_and_external_branch_matches"], report["stock_functions"])


if __name__ == "__main__":
    unittest.main()
