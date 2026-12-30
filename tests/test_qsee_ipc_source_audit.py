import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class QseeIpcSourceAuditTests(unittest.TestCase):
    def test_source_crc_and_runtime_evidence(self):
        def read(name):
            return json.loads((ROOT / "validation" / name).read_text())

        summary = read("qsee-ipc-irq-bridge-source-audit-candidate.json")
        audit_path = ROOT / summary["source_crc_audit"]
        self.assertEqual(hashlib.sha256(audit_path.read_bytes()).hexdigest(),
                         summary["source_crc_audit_sha256"])
        audit = json.loads(audit_path.read_text())
        self.assertEqual(audit["source_crc_matches"], 37)
        self.assertEqual(audit["without_source_crc"], [])
        self.assertEqual(sum(summary["provider_counts"].values()), 37)
        runtime = read("qsee-ipc-irq-bridge-source-runtime.json")
        versions = read("qsee-ipc-irq-bridge-source-versions.json")
        self.assertTrue(runtime["match"])
        self.assertEqual(runtime["candidate_sha256"], summary["candidate_sha256"])
        self.assertEqual(versions["candidate_sha256"], summary["candidate_sha256"])
        self.assertEqual(len(versions["imports"]["matching"]), 37)
        self.assertFalse(summary["loaded_this_round"])
        self.assertFalse(summary["hardware_tested_this_round"])
        self.assertEqual(summary["reconstruction_stage"], "PARTIAL")


if __name__ == "__main__":
    unittest.main()
