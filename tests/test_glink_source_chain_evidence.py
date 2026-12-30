# SPDX-License-Identifier: GPL-2.0-only
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "validation"


def load(name):
    return json.loads((V / (name + ".json")).read_text())


class GlinkSourceChainEvidenceTests(unittest.TestCase):
    def test_glink_smem_runtime_and_versions(self):
        prefix = "qcom-glink-smem-source-review-"
        report = load(prefix + "candidate")
        self.assertTrue(report["normalized_runtime_match"])
        self.assertEqual(report["matching_raw_functions"], 13)
        self.assertEqual(report["provider_counts"],
                         {"source_built_kernel": 26, "source_built_module_export": 9})
        self.assertEqual(report["module_provider_states"]["qcom_glink"], "partial_diagnostic")
        builds = load(prefix + "reproducibility")["clean_build_sha256"]
        self.assertEqual(builds, [report["candidate_sha256"]] * 2)
        for row in load(prefix + "functions").values():
            self.assertEqual(row["stock"]["raw_sha256"], row["candidate"]["raw_sha256"])

    def test_remoteproc_uses_source_built_exports(self):
        symbols = load("rproc-ssr-order-source-crcs")["symbols"]
        self.assertEqual(len(symbols), 82)
        for row in symbols.values():
            if row["kind"] == "source_built_module_export":
                report = json.loads((ROOT / row["provider_report"]).read_text())
                self.assertEqual(row["provider_sha256"], report["candidate_sha256"])
        self.assertEqual(load("qcom-glink-strict-attempt")["state"], "partial_diagnostic")

    def test_glink_smem_provider_provenance(self):
        symbols = load("qcom-glink-smem-source-review-source-crcs")["symbols"]
        self.assertEqual(len(symbols), 35)
        for row in symbols.values():
            if row["kind"] == "source_built_module_export":
                report = json.loads((ROOT / row["provider_report"]).read_text())
                self.assertEqual(row["provider_sha256"], report["candidate_sha256"])


if __name__ == "__main__":
    unittest.main()
