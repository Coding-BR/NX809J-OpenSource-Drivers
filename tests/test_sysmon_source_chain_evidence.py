# SPDX-License-Identifier: GPL-2.0-only
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "validation"


def load(name):
    return json.loads((V / (name + ".json")).read_text())


class SysmonSourceChainEvidenceTests(unittest.TestCase):
    def test_runtime_and_versions(self):
        report = load("qcom-sysmon-chain-candidate")
        self.assertTrue(report["normalized_runtime_match"])
        self.assertEqual(report["matching_raw_functions"], 21)
        self.assertEqual(report["matching_import_count"], 50)
        self.assertEqual(report["matching_export_count"], 4)
        self.assertEqual(report["kcfi"]["function_exports"], 4)
        self.assertEqual(report["provider_counts"],
                         {"source_built_kernel": 40, "source_built_module_export": 10})
        self.assertEqual(report["module_provider_states"]["rproc_qcom_common"],
                         "offline_match_with_partial_provider")

    def test_source_providers_and_reproducibility(self):
        for row in load("qcom-sysmon-chain-source-crcs")["symbols"].values():
            if row["kind"] == "source_built_module_export":
                proof = json.loads((ROOT / row["provider_report"]).read_text())
                self.assertEqual(row["provider_sha256"], proof["candidate_sha256"])
        builds = load("qcom-sysmon-chain-reproducibility")["clean_build_sha256"]
        self.assertEqual(builds, [load("qcom-sysmon-chain-candidate")["candidate_sha256"]] * 2)


if __name__ == "__main__":
    unittest.main()
