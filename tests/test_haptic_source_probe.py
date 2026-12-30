import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class HapticSourceProbeTests(unittest.TestCase):
    def test_sources_are_pinned(self):
        reference = ROOT / "references/nx809j-haptic-86938-source-probe"
        for entry in json.loads((reference / "sources.json").read_text()):
            data = (reference / entry["path"]).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), entry["local_sha256"])
            self.assertEqual(hashlib.sha256(data.replace(b"\n", b"\r\n")).hexdigest(),
                             entry["source_sha256"])

    def test_probe_remains_object_only(self):
        report = json.loads((ROOT / "validation/haptic-86938-source-probe/report.json").read_text())
        self.assertEqual(report["state"], "source_probe_only")
        self.assertFalse(report["module_built"])
        self.assertFalse(report["device_test"])
        self.assertEqual(report["raw_matches"], 5)
        self.assertTrue(report["stock_only_import_names"])
        self.assertTrue(report["candidate_only_import_names"])


if __name__ == "__main__":
    unittest.main()
