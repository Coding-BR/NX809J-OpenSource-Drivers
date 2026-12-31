# SPDX-License-Identifier: GPL-2.0-only
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "validation/mdt-loader-20261231"
REF = ROOT / "references/nx809j-msm-eva-source-abi"


class MdtLoaderReview(unittest.TestCase):
    def test_source_crc_and_partial_state(self):
        plan = json.loads((REF / "mdt-loader-kernel-crc-plan.json").read_text())
        patch = plan["diagnostic_patch"]
        self.assertEqual(hashlib.sha256((ROOT / patch["path"]).read_bytes()).hexdigest(), patch["sha256"])
        report = json.loads((EVIDENCE / "report.json").read_text())
        kernel = json.loads((EVIDENCE / "kernel-crcs.json").read_text())
        self.assertEqual(kernel["matching_symbols"], 16)
        self.assertEqual(kernel["mismatches"], [])
        self.assertEqual(report["matching_import_versions"], 20)
        self.assertEqual(report["kernel_source_imports"] + len(report["scm_source_imports"]), 20)
        self.assertEqual(report["matching_export_versions"], 4)
        self.assertIn("qcom_mdt_pas_init", report["export_differences"])
        self.assertFalse(report["normalized_runtime_match"])
        self.assertFalse(report["device_test"])
        self.assertFalse(report["signed"])

    def test_type_probes_do_not_resolve_crc(self):
        probes = json.loads((EVIDENCE / "type-probes.json").read_text())
        self.assertEqual(probes["stock_kcfi"], probes["candidate_kcfi"])
        self.assertNotIn("0xbdfd5937", probes["flag_type_probes"].values())


if __name__ == "__main__":
    unittest.main()
