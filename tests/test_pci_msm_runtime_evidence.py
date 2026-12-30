import hashlib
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
        self.assertEqual(summary["provider_counts"]["source_built_kernel"], 188)
        self.assertEqual(summary["provider_counts"]["source_built_provider_object"], 1)
        audit_path = ROOT / summary["source_crc_audit"]
        self.assertEqual(hashlib.sha256(audit_path.read_bytes()).hexdigest(),
                         summary["source_crc_audit_sha256"])
        audit = json.loads(audit_path.read_text())
        self.assertEqual(audit["source_crc_matches"], 201)
        self.assertEqual(audit["without_source_crc"], [])
        self.assertEqual(summary["provider_counts"]["source_built_module"], 8)
        self.assertEqual(summary["provider_counts"]["source_built_partial_provider"], 1)
        providers = read("pci-msm-provider-source-abis.json")
        self.assertEqual(len(providers["symbols"]), 9)
        for provider in providers["providers"].values():
            self.assertEqual(hashlib.sha256((ROOT / provider["source"]).read_bytes()).hexdigest(),
                             provider["source_sha256"])
            self.assertEqual(hashlib.sha256((ROOT / provider["report"]).read_bytes()).hexdigest(),
                             provider["report_sha256"])
        kernel = json.loads((ROOT / "validation/pci-msm-kernel-source-abis.json").read_text())
        self.assertEqual(len(kernel["objects"]), 39)
        self.assertEqual(len(kernel["symbols"]), 82)
        self.assertEqual(kernel["differences"], [])
        for path, digest in audit["report_sha256"].items():
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest)
        for entry in audit["matched"].values():
            self.assertEqual(len(entry["source_sha256"]), 64)
            self.assertTrue(entry["upstream_url"])
        self.assertTrue(repro["identical"])
        self.assertEqual(repro["sha256"], runtime["candidate_sha256"])
        self.assertFalse(summary["hardware_tested"])
        self.assertFalse(summary["loaded"])
        self.assertEqual(summary["reconstruction_stage"], "PARTIAL")


if __name__ == "__main__":
    unittest.main()
