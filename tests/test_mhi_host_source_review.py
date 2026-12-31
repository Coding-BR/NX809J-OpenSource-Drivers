# SPDX-License-Identifier: GPL-2.0-only
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-mhi-host-review"
V = ROOT / "validation"


def evidence(name):
    return json.loads((V / ("mhi-host-source-review-" + name + ".json")).read_text())


class MhiHostSourceReviewTests(unittest.TestCase):
    def test_source_hashes_and_provenance(self):
        manifest = json.loads((REF / "sources.json").read_text())
        for name, row in manifest["files"].items():
            data = (ROOT / "drivers/mhi-host-review" / name).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), row["local_sha256"])
            self.assertTrue(row.get("url") or row.get("source_record"))
        kernel = json.loads((REF / "kernel-sources.json").read_text())
        self.assertEqual(sum(len(row["symbols"]) for row in kernel.values()), 129)
        self.assertTrue(all(row["upstream_url"].startswith("https://") for row in kernel.values()))

    def test_offline_evidence(self):
        report, runtime, sources = map(evidence, ("report", "runtime", "sources"))
        self.assertEqual(report["matching_function_bytes"], 215)
        self.assertEqual(report["kcfi_prefixes"], 201)
        self.assertTrue(report["normalized_runtime_match"])
        self.assertTrue(runtime["match"])
        self.assertEqual(runtime["record_comparisons"]["jump_table"]["count"], 26)
        self.assertEqual(runtime["record_comparisons"]["alternatives"]["count"], 25)
        self.assertEqual(len(sources["symbols"]), 134)
        for row in sources["symbols"].values():
            if row["owner"] != "vmlinux":
                self.assertTrue(row["function_sha256"] and row["kcfi"])
        repeated = evidence("reproducibility")
        self.assertEqual(repeated["independent_build_sha256"], [report["candidate_sha256"]] * 2)
        self.assertFalse(report["device_installation"])
        self.assertFalse(report["hardware_test"])


if __name__ == "__main__":
    unittest.main()
