# SPDX-License-Identifier: GPL-2.0-only
import json
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class MemBufBootTrialTests(unittest.TestCase):
    def test_guarded_script_matches_verified_pair(self):
        report = json.loads((ROOT / "validation/mem-buf-boot-trial-20270102.json").read_text())
        script = ROOT / "tools/mem_buf_boot_trial.sh"
        text = script.read_text()
        values = dict(re.findall(r"^(OLDV|OLDB|NEWV|NEWB)=([0-9a-f]{64})$", text, re.M))
        self.assertEqual(values, {
            "OLDV": report["recovery_images"]["vendor_boot"]["sha256"],
            "OLDB": report["recovery_images"]["vbmeta"]["sha256"],
            "NEWV": report["vendor_boot_sha256"], "NEWB": report["vbmeta_sha256"],
        })
        self.assertIn("--authorized-mem-buf-write", text)
        self.assertIn("--authorized-mem-buf-restore", text)
        self.assertIn("--preflight", text)
        subprocess.run(["sh", "-n", str(script)], check=True)

    def test_baseline_matches_recovery_pair(self):
        report = json.loads((ROOT / "validation/mem-buf-boot-trial-20270102.json").read_text())
        baseline = json.loads((ROOT / "validation/mem-buf-device-baseline-20270102.json").read_text())
        self.assertEqual(baseline["status"], "PASS_IDENTITY_AND_BINDING")
        for name in ("vendor_boot", "vbmeta"):
            self.assertEqual(baseline["values"][name], report["recovery_images"][name]["sha256"])
        self.assertTrue(baseline["read_only"])


if __name__ == "__main__":
    unittest.main()
