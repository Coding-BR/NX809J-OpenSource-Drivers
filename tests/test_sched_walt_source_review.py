import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-sched-walt-source-review"


class SchedWaltSourceReview(unittest.TestCase):
    def test_pinned_files(self):
        manifest = json.loads((REF / "source-manifest.json").read_text())
        for entry in manifest["files"]:
            with self.subTest(path=entry["path"]):
                data = (ROOT / entry["local_path"]).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), entry["sha256"])
                blob = b"blob " + str(len(data)).encode() + b"\0" + data
                self.assertEqual(hashlib.sha1(blob).hexdigest(), entry["git_blob"])

    def test_report_provenance_and_limits(self):
        report = json.loads((ROOT / "validation/sched-walt-source-review.json").read_text())
        for name, filename in (("source_manifest_sha256", "source-manifest.json"),
                               ("build_config_sha256", "build.json")):
            self.assertEqual(report[name], hashlib.sha256((REF / filename).read_bytes()).hexdigest())
        self.assertFalse(report["installed"])
        self.assertFalse(report["device_test"])
        self.assertEqual(report["state"], "partial_object_diagnostic")
        self.assertEqual(report["matching_stock_export_crcs"],
                         len(report["stock_export_crcs"]))
        self.assertEqual(report["sched_walt_oscillate"]["source_crc"],
                         report["sched_walt_oscillate"]["stock_crc"])
        self.assertTrue(report["sched_walt_oscillate"]["raw_match"])
        self.assertTrue(report["stock_only_functions"])


if __name__ == "__main__":
    unittest.main()
