# SPDX-License-Identifier: GPL-2.0-only
import csv
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class MemBufDevReviewTests(unittest.TestCase):
    def test_stock_manifest_matches_inventory(self):
        manifest = json.loads((ROOT / "references/nx809j-mem-buf-dev/boot-stock-manifest.json").read_text())
        with (ROOT / "inventory/vendor_boot_only.csv").open() as f:
            inventory = {r["file"]: r["sha256"] for r in csv.DictReader(f)}
        for entry in manifest["entries"]:
            self.assertEqual(inventory[Path(entry["path"]).name], entry["sha256"])

    def test_offline_comparison_scope(self):
        report = json.loads((ROOT / "validation/mem-buf-dev-reproducibility-20270102.json").read_text())
        self.assertTrue(report["identical_clean_builds"])
        self.assertEqual(report["checks"]["raw_functions"], 116)
        self.assertEqual(report["checks"]["import_crcs"], 104)
        self.assertEqual(report["checks"]["export_crcs"], 67)
        self.assertEqual(report["checks"]["kcfi_prefixes"], 104)



class MemBufDevTrialTests(unittest.TestCase):
    def test_script_matches_verified_pair(self):
        import re
        import subprocess
        report = json.loads((ROOT / "validation/mem-buf-dev-boot-trial-20270102.json").read_text())
        script = ROOT / "tools/mem_buf_dev_boot_trial.sh"
        values = dict(re.findall(r"^(OLDV|OLDB|NEWV|NEWB)=([0-9a-f]{64})$", script.read_text(), re.M))
        self.assertEqual(values, {
            "OLDV": report["recovery_images"]["vendor_boot"]["sha256"],
            "OLDB": report["recovery_images"]["vbmeta"]["sha256"],
            "NEWV": report["vendor_boot_sha256"], "NEWB": report["vbmeta_sha256"],
        })
        self.assertTrue(report["previous_mem_buf_preserved"])
        self.assertTrue(report["previous_mem_buf_msgq_preserved"])
        subprocess.run(["sh", "-n", str(script)], check=True)

if __name__ == "__main__":
    unittest.main()
