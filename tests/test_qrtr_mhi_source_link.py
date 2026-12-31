# SPDX-License-Identifier: GPL-2.0-only
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def evidence(name):
    return json.loads((ROOT / "validation" / ("qrtr-mhi-source-link-" + name + ".json")).read_text())


class QrtrMhiSourceLinkTests(unittest.TestCase):
    def test_source_link_and_emulation(self):
        report, runtime, sources, emu = map(evidence, ("report", "runtime", "sources", "emulation"))
        self.assertTrue(report["normalized_runtime_match"] and runtime["match"] and emu["match"])
        self.assertEqual(report["source_provider_counts"], {"vmlinux": 17, "mhi": 5, "qrtr": 3})
        self.assertEqual(len(sources["symbols"]), 25)
        self.assertEqual(emu["case_count"], 13)
        self.assertEqual(emu["candidate_sha256"], report["candidate_sha256"])
        self.assertEqual(evidence("reproducibility")["independent_build_sha256"],
                         [report["candidate_sha256"]] * 2)
        self.assertFalse(report["device_installation"])

    def test_mhi_provider_is_verified(self):
        source = evidence("sources")
        mhi = json.loads((ROOT / "validation/mhi-host-source-review-report.json").read_text())
        self.assertEqual(source["providers"]["mhi"], mhi["candidate_sha256"])
        self.assertTrue(mhi["normalized_runtime_match"])


if __name__ == "__main__":
    unittest.main()
