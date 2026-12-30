import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references"


class RemoteprocSourceTests(unittest.TestCase):
    def test_partial_references_pin_the_existing_sources(self):
        pairs = [
            ("nx809j-qcom-sysmon-source-partial", "nx809j-qcom-sysmon-source-abi"),
            ("nx809j-rproc-qcom-common-source-partial", "nx809j-rproc-qcom-common-source-abi"),
        ]
        for partial, original in pairs:
            with self.subTest(reference=partial):
                sources = json.loads((REF / partial / "sources.json").read_text())
                original_sources = json.loads((REF / original / "sources.json").read_text())
                self.assertEqual(sources[:-1], original_sources)
                self.assertEqual(sources[-1]["target"], "build-config.h")
                for entry in sources:
                    self.assertEqual(hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest(),
                                     entry["sha256"])
                config = json.loads((REF / partial / "diagnostic.json").read_text())
                self.assertFalse(config["require_source_match"])
                self.assertTrue(config["verify_dependencies"])
        sysmon = json.loads((REF / pairs[0][0] / "diagnostic.json").read_text())
        self.assertIn({"module": "rproc_qcom_common", "reference": pairs[1][0]},
                      sysmon["source_providers"])

    def test_glink_partial_references_pin_existing_sources(self):
        for name in ("qcom-glink", "qcom-glink-smem"):
            with self.subTest(reference=name):
                partial = REF / ("nx809j-" + name + "-source-partial")
                original = REF / ("nx809j-" + name + "-source-abi")
                sources = json.loads((partial / "sources.json").read_text())
                self.assertEqual(sources, json.loads((original / "sources.json").read_text()))
                for entry in sources:
                    self.assertEqual(hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest(),
                                     entry["sha256"])
                config = json.loads((partial / "diagnostic.json").read_text())
                self.assertFalse(config["require_source_match"])
                self.assertTrue(config["allow_partial_cache"])

    def test_recorded_results_remain_partial(self):
        report = json.loads((ROOT / "validation/qcom-q6v5-source-remoteproc-candidate.json").read_text())
        self.assertEqual(report["state"], "partial_diagnostic")
        self.assertTrue(report["source_remoteproc_chain"])
        self.assertFalse(report["device_test"])
        self.assertFalse(report["normalized_runtime_match"])
        self.assertEqual(report["matching_import_crcs"], 47)
        self.assertEqual(report["matching_export_count"], 13)
        self.assertEqual(len(report["kcfi"]), 13)
        self.assertTrue(all(entry["match"] for entry in report["kcfi"].values()))
        for name in ("qcom_sysmon", "rproc_qcom_common", "zlog_common"):
            self.assertFalse(report["provider_proofs"][name]["export_metadata_bridge"])
        glink = json.loads((ROOT / "validation/qcom-q6v5-source-remoteproc/qcom_glink-report.json").read_text())
        self.assertEqual(glink["state"], "partial_diagnostic")
        self.assertEqual(glink["matching_raw_functions"], 49)
        self.assertEqual(glink["function_count"], 50)


if __name__ == "__main__":
    unittest.main()
