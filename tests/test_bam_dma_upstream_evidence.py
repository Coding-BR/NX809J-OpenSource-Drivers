# SPDX-License-Identifier: GPL-2.0-only
import hashlib
import json
from collections import Counter
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "validation"


def load(name):
    return json.loads((V / name).read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class BamDmaUpstreamEvidenceTests(unittest.TestCase):
    def test_primary_source_is_pinned(self):
        sources = json.loads((ROOT / "references/nx809j-bam-dma/sources.json").read_text())
        source = sources[0]
        self.assertEqual(sha(ROOT / source["path"]), source["source_sha256"])
        self.assertEqual(sha(ROOT / source["original_local_path"]), source["source_sha256"])

    def test_source_crc_provenance(self):
        report = load("bam-dma-source-crc-abis.json")
        self.assertEqual(report["import_count"], 82)
        self.assertEqual(len(report["symbols"]), 82)
        self.assertEqual(Counter(row["kind"] for row in report["symbols"].values()),
                         {"source_built_kernel": 79, "source_built_module_export": 3})
        for row in report["symbols"].values():
            self.assertRegex(row["compiled_crc"], r"^0x[0-9a-f]{8}$")
            if row["kind"] == "source_built_module_export":
                provider = json.loads((ROOT / row["provider_report"]).read_text())
                self.assertEqual(row["provider_sha256"], provider["candidate_sha256"])
                self.assertEqual(provider["state"], "offline_source_match")

    def test_runtime_and_functions(self):
        self.assertTrue(load("bam-dma-upstream-runtime.json")["object_normalized_match"])
        functions = load("bam-dma-upstream-raw-functions.json")
        self.assertEqual(len(functions), 33)
        for row in functions.values():
            self.assertEqual(row["stock"]["raw_sha256"], row["candidate"]["raw_sha256"])
            self.assertTrue(row["direct_external_branches_match"])
            self.assertTrue(row["indirect_call_count_matches"])

    def test_versions_and_reproducibility(self):
        versions = load("bam-dma-upstream-versions.json")
        self.assertEqual(len(versions["imports"]["matching"]), 82)
        self.assertFalse(versions["imports"]["crc_differences"])
        builds = load("bam-dma-upstream-reproducibility.json")
        self.assertEqual(len(builds["clean_build_sha256"]), 2)
        self.assertEqual(len(set(builds["clean_build_sha256"])), 1)
        self.assertEqual(builds["clean_build_sha256"][0],
                         load("bam-dma-upstream-source-candidate.json")["candidate_sha256"])

    def test_simulation_and_optional_variant(self):
        stock = load("bam-dma-upstream-arm64.json")
        balanced = load("bam-dma-balanced-pm-review.json")
        self.assertEqual(stock["cases"], 5088)
        self.assertEqual(stock["unexpected_differences"], 0)
        self.assertEqual(stock["corrected_pm_failure_references"], 0)
        self.assertEqual(balanced["expected_pm_failure_differences"], 2112)
        self.assertFalse(balanced["normalized_runtime_match"])
        self.assertFalse(load("bam-dma-upstream-source-candidate.json")["installed"])


if __name__ == "__main__":
    unittest.main()
