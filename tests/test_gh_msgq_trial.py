# SPDX-License-Identifier: GPL-2.0-only
import json
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class GhMsgqTrialTests(unittest.TestCase):
    def test_verified_pair_matches_script(self):
        report = json.loads((ROOT / "validation/gh-msgq-boot-trial-20270102.json").read_text())
        script = ROOT / "tools/gh_msgq_boot_trial.sh"
        hashes = dict(re.findall(r"^(OLDV|OLDB|NEWV|NEWB)=([0-9a-f]{64})$", script.read_text(), re.M))
        self.assertEqual(hashes, {
            "OLDV": report["recovery_images"]["vendor_boot"]["sha256"],
            "OLDB": report["recovery_images"]["vbmeta"]["sha256"],
            "NEWV": report["vendor_boot_sha256"], "NEWB": report["vbmeta_sha256"],
        })
        self.assertTrue(report["previous_mem_buf_preserved"])
        self.assertTrue(report["previous_mem_buf_msgq_preserved"])
        self.assertTrue(report["previous_mem_buf_dev_preserved"])
        subprocess.run(["sh", "-n", str(script)], check=True)


if __name__ == "__main__":
    unittest.main()
