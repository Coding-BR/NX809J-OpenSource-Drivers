import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-dwc3-msm-source-partial"
EVIDENCE = ROOT / "validation/dwc3-msm-source-partial"


def load(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Dwc3SourcePartialTests(unittest.TestCase):
    def test_source_provenance(self):
        sources = load(REF / "sources.json")
        provenance = load(REF / "provenance.json")
        self.assertEqual(len(sources), len(provenance))
        for source, origin in zip(sources, provenance):
            self.assertEqual(source["path"], origin["path"])
            self.assertEqual(sha(ROOT / source["path"]), source["sha256"])
            self.assertTrue(origin["license"])
            if origin["role"] == "pinned_upstream":
                self.assertIn(origin["revision"], origin["url"])

    @unittest.skipUnless(shutil.which("patch"), "patch is required")
    def test_derived_core_replays_pinned_patch(self):
        origin = next(x for x in load(REF / "provenance.json") if x["role"] == "derived")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            shutil.copyfile(ROOT / origin["base"], folder / "dwc3-msm-core.c")
            subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                            str(ROOT / origin["patch"])], cwd=folder, check=True,
                           capture_output=True)
            self.assertEqual(sha(folder / "dwc3-msm-core.c"), sha(ROOT / origin["path"]))

    def test_versions_and_runtime_are_scoped(self):
        report = load(ROOT / "validation/dwc3-msm-source-partial-candidate.json")
        versions = load(EVIDENCE / "versions.json")
        self.assertEqual(len(versions["imports"]["matching"]), 210)
        self.assertEqual(versions["imports"]["candidate_only"], ["class_destroy"])
        self.assertFalse(versions["imports"]["stock_only"])
        self.assertFalse(versions["imports"]["crc_differences"])
        self.assertEqual(len(versions["exports"]["matching"]), 10)
        self.assertTrue(all(x["match"] for x in report["kcfi"].values()))
        self.assertEqual(report["provider_counts"],
                         {"source_built_kernel": 195, "source_built_module_export": 15})
        self.assertEqual(report["module_provider_states"]["wcd_usbss_i2c"], "partial_diagnostic")
        self.assertFalse(report["normalized_runtime_match"])
        self.assertFalse(report["device_test"])
        self.assertFalse(load(EVIDENCE / "runtime.json")["match"])
        repeat = load(EVIDENCE / "reproducibility.json")
        self.assertEqual(repeat["candidate_sha256_first"], repeat["candidate_sha256_repeat"])

    def test_function_evidence(self):
        values = load(EVIDENCE / "functions.json").values()
        shared = [x for x in values if x["stock"] and x["candidate"]]
        for field, expected in (("raw_sha256", 57), ("normalized_internal_calls_sha256", 62)):
            self.assertEqual(sum(x["stock"][field] == x["candidate"][field]
                                 and x["direct_external_branches_match"] for x in shared), expected)

    def test_wcd_extra_import_is_recorded(self):
        ref = ROOT / "references/nx809j-wcd-usbss-i2c-source-diagnostic"
        for source in load(ref / "sources.json"):
            self.assertEqual(sha(ROOT / source["path"]), source["sha256"])
        report = load(ROOT / "validation/wcd-usbss-i2c-source-diagnostic/report.json")
        self.assertEqual(report["additional_imports"], ["regulator_bulk_disable"])
        self.assertFalse(report["normalized_runtime_match"])


if __name__ == "__main__":
    unittest.main()
