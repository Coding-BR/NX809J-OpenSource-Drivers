# SPDX-License-Identifier: GPL-2.0-only
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def report(name):
    return json.loads((ROOT / "validation" / ("qcacld3-header-map-" + name + ".json")).read_text())


class Qcacld3SourceTriage(unittest.TestCase):
    def test_same_candidate_and_counts(self):
        baseline = report("baseline")
        sha = baseline["candidate_sha256"]
        for name in ("relocations", "chain-mask", "triage", "branches", "line-arguments",
                     "numbered-bss", "wmm-table", "paths"):
            self.assertEqual(report(name)["candidate_sha256"], sha, name)
        self.assertEqual(baseline["imports"]["matching"], 595)
        self.assertEqual(report("chain-mask")["matching"], 792)
        triage = report("triage")
        self.assertEqual(sum(triage["counts"].values()), 800)
        self.assertEqual(report("relocations")["matching_function_names_with_references"], 18416)

    def test_scoped_proofs(self):
        branches = report("branches")
        self.assertEqual((branches["matching"], len(branches["functions"])), (9, 11))
        self.assertEqual(report("line-arguments")["function_count"], 89)
        wmm = report("wmm-table")
        self.assertTrue(wmm["symbolic_instructions_match"])
        self.assertTrue(wmm["allocation_line"]["symbolic_instructions_match"])
        self.assertEqual(wmm["entries"], 208)
        self.assertTrue(report("numbered-bss")["match"])
        self.assertFalse(any(report("paths")["build_source_root_occurrences"].values()))

    def test_corrected_ipa_link_table(self):
        d = json.loads((ROOT / "validation/qcacld3-ipa-link-table-reproduction.json").read_text())
        self.assertTrue(d["tables_identical"] and d["providers_identical"])
        self.assertEqual(d["previous_table_sha256"], d["corrected_table_sha256"])
        ipa = json.loads((ROOT / "validation/qcacld3-ipa-full-audit.json").read_text())
        self.assertEqual(d["corrected_ipa_sha256"], ipa["candidate_sha256"])


if __name__ == "__main__":
    unittest.main()
