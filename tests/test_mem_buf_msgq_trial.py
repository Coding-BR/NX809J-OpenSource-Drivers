# SPDX-License-Identifier: GPL-2.0-only
import csv
import json
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class MemBufMsgqTrialTests(unittest.TestCase):
    def test_script_matches_pair(self):
        report = json.loads((ROOT / "validation/mem-buf-msgq-boot-trial-20270102.json").read_text())
        script = ROOT / "tools/mem_buf_msgq_boot_trial.sh"
        values = dict(re.findall(r"^(OLDV|OLDB|NEWV|NEWB)=([0-9a-f]{64})$", script.read_text(), re.M))
        self.assertEqual(values, {
            "OLDV": report["recovery_images"]["vendor_boot"]["sha256"],
            "OLDB": report["recovery_images"]["vbmeta"]["sha256"],
            "NEWV": report["vendor_boot_sha256"], "NEWB": report["vbmeta_sha256"],
        })
        subprocess.run(["sh", "-n", str(script)], check=True)

    def test_manifest_matches_inventory(self):
        manifest = json.loads((ROOT / "references/nx809j-mem-buf-msgq/boot-stock-manifest.json").read_text())
        with (ROOT / "inventory/vendor_boot_only.csv").open() as f:
            inventory = {row["file"]: row["sha256"] for row in csv.DictReader(f)}
        self.assertEqual(manifest["device"]["codename"], "NX809J")
        for entry in manifest["entries"]:
            self.assertEqual(inventory[Path(entry["path"]).name], entry["sha256"])

    def test_offline_report_is_not_device_validation(self):
        report = json.loads((ROOT / "validation/mem-buf-msgq-boot-trial-20270102.json").read_text())
        self.assertEqual(report["status"], "PASS_OFFLINE_PAIR")
        self.assertFalse(report["device_writes"])
        self.assertTrue(report["previous_mem_buf_preserved"])


if __name__ == "__main__":
    unittest.main()
