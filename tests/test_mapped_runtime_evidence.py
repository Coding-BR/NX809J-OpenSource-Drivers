import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class MappedRuntimeEvidenceTests(unittest.TestCase):
    def test_mapped_reports_and_versions_share_artifact(self):
        for name, imports, exports in (("btfmcodec", 64, 3), ("rmnet-ctl", 27, 6)):
            with self.subTest(name=name):
                runtime = json.loads((ROOT / "validation" / (name + "-mapped-runtime.json")).read_text())
                versions = json.loads((ROOT / "validation" / (name + "-mapped-versions.json")).read_text())
                self.assertTrue(runtime["match"])
                self.assertTrue(all(runtime["content_sections"].values()))
                self.assertTrue(all(runtime["relocation_sections"].values()))
                self.assertEqual(runtime["candidate_sha256"], versions["candidate_sha256"])
                self.assertEqual(runtime["stock_sha256"], versions["stock_sha256"])
                self.assertEqual(len(versions["imports"]["matching"]), imports)
                self.assertEqual(len(versions["exports"]["matching"]), exports)
                self.assertIsNotNone(runtime["anonymous_rodata_map"])


if __name__ == "__main__":
    unittest.main()
