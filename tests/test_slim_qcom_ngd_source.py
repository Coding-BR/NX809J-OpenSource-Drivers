import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SlimNgdSourceTests(unittest.TestCase):
    def test_pinned_sources(self):
        for reference in ("nx809j-slim-qcom-ngd-source-partial",
                          "nx809j-pdr-interface-source-partial"):
            directory = ROOT / "references" / reference
            for entry in json.loads((directory / "sources.json").read_text()):
                with self.subTest(path=entry["path"]):
                    self.assertEqual(hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest(),
                                     entry["sha256"])

    def test_partial_results(self):
        directory = ROOT / "validation/slim-qcom-ngd-source-partial"
        report = json.loads((ROOT / "validation/slim-qcom-ngd-source-partial-candidate.json").read_text())
        self.assertEqual(report["state"], "partial_diagnostic")
        self.assertFalse(report["device_test"])
        self.assertFalse(report["normalized_runtime_match"])
        self.assertEqual(sum(report["provider_counts"].values()), 118)
        functions = json.loads((directory / "functions.json").read_text())
        normalized = sum(bool(v["stock"] and v["candidate"] and v["direct_external_branches_match"]
                              and v["stock"]["normalized_internal_calls_sha256"]
                              == v["candidate"]["normalized_internal_calls_sha256"])
                         for v in functions.values())
        self.assertEqual((len(functions), normalized), (44, 41))
        pdr = json.loads((directory / "pdr-interface-report.json").read_text())
        self.assertEqual((pdr["matching_raw_functions"], pdr["function_count"]), (14, 14))
        self.assertTrue(pdr["normalized_runtime_match"])
        self.assertEqual(pdr["state"], "partial_diagnostic")

    def test_matching_qmi_layout(self):
        reference = ROOT / "references/nx809j-slim-qcom-ngd-qmi-source-partial"
        config = json.loads((reference / "diagnostic.json").read_text())
        self.assertIn("include/linux/soc/qcom/qmi.h", config["module_forced_includes"])
        for entry in json.loads((reference / "sources.json").read_text()):
            self.assertEqual(hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest(),
                             entry["sha256"])
        report = json.loads((ROOT / "validation/slim-qcom-ngd-qmi-source-candidate.json").read_text())
        self.assertEqual((report["matching_raw_functions"], report["function_count"]), (44, 44))
        self.assertTrue(report["normalized_runtime_match"])
        self.assertTrue(report["dependencies_match"])
        self.assertEqual(sum(report["provider_counts"].values()), 118)
        self.assertEqual(report["module_provider_states"]["rproc_qcom_common"], "partial_diagnostic")
        self.assertFalse(report["device_test"])


if __name__ == "__main__":
    unittest.main()
