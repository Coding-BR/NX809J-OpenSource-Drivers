import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class BluetoothRmnetSourceAuditTests(unittest.TestCase):
    def test_source_and_provider_scopes(self):
        expected = {
            "btfmcodec": (64, 64, 0, []),
            "rmnet_ctl": (27, 23, 3, ["ipa_rmnet_ctl_xmit"]),
        }
        for module, (total, objects, probes, missing) in expected.items():
            with self.subTest(module=module):
                report = json.loads((ROOT / f"validation/{module}-source-crc-audit.json").read_text())
                self.assertEqual(report["import_count"], total)
                self.assertEqual(len(report["matched"]), total)
                self.assertEqual(report["source_object_crc_matches"], objects)
                self.assertEqual(report["type_probe_crc_matches"], probes)
                self.assertEqual(report["without_source_crc"], missing)
                for path, digest in report["report_sha256"].items():
                    self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest)

    def test_ipa_probe_does_not_hide_mismatch(self):
        probe = json.loads((ROOT / "validation/rmnet-ipa-type-probe.json").read_text())
        self.assertFalse(probe["device_loaded"])
        self.assertTrue(all(c["stock_provider_match"] for c in probe["checks"].values()))
        self.assertFalse(probe["checks"]["ipa_rmnet_ctl_xmit"]["probe_match"])
        self.assertEqual(sum(c["probe_match"] for c in probe["checks"].values()), 3)
        source = ROOT / "drivers/rmnet-ctl/tests/ipa_abi_probe.c"
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(), probe["probe_source_sha256"])


if __name__ == "__main__":
    unittest.main()
