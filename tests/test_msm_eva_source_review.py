# SPDX-License-Identifier: GPL-2.0-only
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PORT = ROOT / "variants/nx809j-msm-eva-port"
REF = ROOT / "references/nx809j-msm-eva-source-abi"
EVIDENCE = ROOT / "validation/msm-eva-20261231-helpers"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class MsmEvaSourceReview(unittest.TestCase):
    def test_pinned_port_and_headers(self):
        plan = json.loads((PORT / "sources.json").read_text())
        self.assertEqual(sha(PORT / "Kbuild"), plan["kbuild_sha256"])
        for name, spec in plan["files"].items():
            self.assertEqual(sha(PORT / name), spec["local_sha256"], name)
        for name, digest in plan["external_headers"].items():
            self.assertEqual(sha(ROOT / name), digest, name)

    def test_provider_sources_and_kbuild(self):
        plan = json.loads((REF / "provider-plan.json").read_text())
        self.assertEqual(len(plan["providers"]), 8)
        for name, provider in plan["providers"].items():
            self.assertEqual(sha(REF / "kbuild" / name), provider["kbuild_sha256"])
            for source in provider["files"]:
                if "path" in source:
                    self.assertEqual(sha(ROOT / source["path"]), source["sha256"], source["path"])
        for source in plan["external_files"]:
            self.assertEqual(sha(ROOT / source["path"]), source["sha256"])

    def test_type_visibility_is_diagnostic(self):
        report = json.loads((EVIDENCE / "type-visibility.json").read_text())
        candidate = json.loads((ROOT / "validation/msm-eva-20261231-candidate.json").read_text())
        self.assertEqual(report["stock_sha256"], candidate["stock_sha256"])
        self.assertEqual(report["candidate_sha256"], candidate["candidate_sha256"])
        self.assertEqual(report["shared_kcfi_tags"], 382)
        self.assertEqual(report["kcfi_differences"], {})
        self.assertEqual(report["stock_only_tags"], [])
        self.assertEqual(report["candidate_only_tags"], [])
        self.assertEqual(report["msm_cvp_open_kcfi"][0], report["msm_cvp_open_kcfi"][1])
        self.assertEqual(len(report["trials"]), 10)
        self.assertTrue(all(not trial["matches_stock"] for trial in report["trials"]))
        self.assertFalse(report["device_test"])

    def test_evidence_does_not_claim_full_equivalence(self):
        candidate = json.loads((ROOT / "validation/msm-eva-20261231-candidate.json").read_text())
        providers = json.loads((EVIDENCE / "source-abi.json").read_text())
        exports = json.loads((EVIDENCE / "exports.json").read_text())
        relocations = json.loads((EVIDENCE / "selected-relocations.json").read_text())
        functions = json.loads((EVIDENCE / "functions.json").read_text())
        self.assertEqual(providers["kernel_source_crcs"] + providers["module_source_crcs"],
                         candidate["import_count"])
        self.assertEqual(providers["missing_direct_symbols"], [])
        self.assertEqual(len(exports["matching_exports"]), candidate["matching_export_count"])
        self.assertIn("msm_cvp_open", exports["mismatches"])
        self.assertTrue(relocations["match"])
        self.assertTrue(functions["match"])
        self.assertFalse(candidate["normalized_runtime_match"])
        self.assertFalse(candidate["device_test"])


if __name__ == "__main__":
    unittest.main()
