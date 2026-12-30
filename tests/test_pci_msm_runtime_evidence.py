import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PciMsmRuntimeEvidenceTests(unittest.TestCase):
    def test_normalized_evidence_is_consistent_and_scoped(self):
        def read(name):
            return json.loads((ROOT / "validation" / name).read_text())

        runtime = read("pci-msm-drv-normalized-runtime.json")
        versions = read("pci-msm-drv-normalized-versions.json")
        summary = read("pci-msm-drv-normalized-candidate.json")
        repro = read("pci-msm-drv-normalized-reproducibility.json")
        self.assertTrue(runtime["match"])
        self.assertEqual(len(runtime["checks"]), 27)
        self.assertTrue(all(runtime["checks"].values()))
        for report in (versions, summary):
            self.assertEqual(report["stock_sha256"], runtime["stock_sha256"])
            self.assertEqual(report["candidate_sha256"], runtime["candidate_sha256"])
        self.assertEqual(len(versions["imports"]["matching"]), 201)
        self.assertEqual(len(versions["exports"]["matching"]), 16)
        self.assertEqual(sum(summary["provider_counts"].values()), 201)
        self.assertEqual(summary["provider_counts"]["diagnostic_stock_kernel_crc"], 188)
        self.assertTrue(repro["identical"])
        self.assertEqual(repro["sha256"], runtime["candidate_sha256"])
        self.assertFalse(summary["hardware_tested"])
        self.assertFalse(summary["loaded"])
        self.assertEqual(summary["reconstruction_stage"], "PARTIAL")


if __name__ == "__main__":
    unittest.main()
