import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SmmuTypeProbeTests(unittest.TestCase):
    def test_type_probe_and_proxy_evidence(self):
        def read(name):
            return json.loads((ROOT / "validation" / name).read_text())

        probe = read("smcinvoke-type-probe.json")
        self.assertEqual(probe["consumer_crc"], probe["provider_crc"])
        self.assertEqual(probe["consumer_crc"], probe["probe_crc"])
        self.assertFalse(probe["device_loaded"])
        summary = read("smmu-proxy-source-audit-candidate.json")
        for path_key, hash_key in (("source_provider_report", "source_provider_report_sha256"),
                                   ("type_probe_report", "type_probe_report_sha256")):
            self.assertEqual(hashlib.sha256((ROOT / summary[path_key]).read_bytes()).hexdigest(),
                             summary[hash_key])
        self.assertEqual(sum(summary["provider_counts"].values()), 38)
        self.assertEqual(summary["provider_counts"]["type_probe"], 1)
        runtime = read("smmu-proxy-source-runtime.json")
        versions = read("smmu-proxy-source-versions.json")
        self.assertTrue(runtime["object_normalized_match"])
        self.assertEqual(runtime["candidate_sha256"], summary["candidate_sha256"])
        self.assertEqual(len(versions["imports"]["matching"]), 38)
        self.assertEqual(len(versions["exports"]["matching"]), 2)
        self.assertFalse(summary["loaded_this_round"])
        self.assertEqual(summary["reconstruction_stage"], "PARTIAL")


if __name__ == "__main__":
    unittest.main()
