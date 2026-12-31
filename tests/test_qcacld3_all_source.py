# SPDX-License-Identifier: GPL-2.0-only
from collections import Counter
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "validation"


def load(name):
    return json.loads((V / (name + ".json")).read_text())


class Qcacld3AllSourceEvidence(unittest.TestCase):
    def test_providers(self):
        p = load("qcacld3-all-source-providers")
        s = load("qcacld3-all-source-summary")
        counts = Counter(row["state"] for row in p["symbols"].values())
        self.assertEqual(dict(counts), p["counts"])
        self.assertEqual(p["counts"], s["provider_counts"])
        self.assertEqual(sum(counts.values()), 595)
        self.assertEqual(counts["stock_diagnostic"], 0)
        self.assertEqual(counts["source_built_partial_module"], 71)
        self.assertEqual(counts["source_built_partial_object"], 3)
        self.assertEqual(Counter(r["owner"] for r in p["symbols"].values()
                                 if r["state"] == "source_built_partial_object"),
                         {"rproc_qcom_common": 2, "sched-walt": 1})

    def test_ipa_scope_and_full_module(self):
        obj = load("qcacld3-ipa-object-audit")
        full = load("qcacld3-ipa-full-audit")
        manifest = ROOT / "references/oneplus-sm8850-dataipa-c368/manifest.json"
        self.assertEqual(obj["manifest_sha256"], hashlib.sha256(manifest.read_bytes()).hexdigest())
        self.assertEqual(obj["counts"]["symbols"], 28)
        self.assertEqual(obj["counts"]["raw_matches"], 28)
        self.assertEqual(obj["counts"]["kcfi_matches"], 28)
        self.assertEqual(obj["counts"]["direct_reference_matches"], 27)
        self.assertEqual(obj["counts"]["table_resolved_matches"], 1)
        self.assertEqual(set(obj["symbols"]), set(full["scoped_symbols"]))
        self.assertEqual(full["functions"]["raw_matches"], 1865)
        self.assertFalse(full["functions"]["raw_differences"])
        self.assertTrue(all(r["raw_match"] and r["kcfi_match"] and
                            (r["direct_match"] or r["table_proof"]["references_match"])
                            for r in full["scoped_symbols"].values()))
        self.assertEqual(full["versions"]["--show-exports"]["matching"], 293)
        self.assertEqual(full["versions"]["--show-modversions"]["matching"], 382)
        self.assertTrue(full["diagnostic_stock_import_crcs"])
        self.assertFalse(full["hardware_tested"])
        self.assertEqual(set(full["local_modem_references"]),
                         {"ipa3_wwan_init", "ipa3_wwan_cleanup"})
        self.assertTrue(all(r["literal"] == "mpss" and r["matching_relocations"] > 0
                            for r in full["local_modem_references"].values()))
        runtime = load("qcacld3-ipa-runtime-summary")
        self.assertEqual(runtime["candidate_sha256"], full["candidate_sha256"])
        self.assertEqual(runtime["direct"]["matching_function_names"], 1812)
        self.assertFalse(runtime["runtime"]["object_normalized_match"])
        classification = load("qcacld3-ipa-direct-classification")
        self.assertEqual(classification["candidate_sha256"], full["candidate_sha256"])
        self.assertEqual(classification["counts"], dict(anonymous_rodata_offsets=51,
                         same_references_unresolved=2, other=0, ambiguous_or_missing=0))
        windows = load("qcacld3-ipa-anonymous-windows")
        tables = load("qcacld3-ipa-table-proofs")
        self.assertEqual(windows["candidate_sha256"], full["candidate_sha256"])
        self.assertEqual(tables["candidate_sha256"], full["candidate_sha256"])
        self.assertEqual((len(windows["pairs"]), windows["matching_windows"]), (39, 37))
        self.assertTrue(all(t["entries"] == 6 and t["bytes"] == 24
                            for t in tables["tables"].values()))

    def test_last_scoped_and_qca(self):
        last = load("qcacld3-last-provider-audit")
        self.assertEqual(len(last["symbols"]), 3)
        self.assertTrue(all(r["raw_match"] and r["kcfi_match"] and r["direct_references_match"]
                            for r in last["symbols"].values()))
        s = load("qcacld3-all-source-summary")
        baseline = load("qcacld3-all-source-baseline")
        self.assertEqual(s["candidate_sha256"], baseline["candidate_sha256"])
        self.assertEqual(baseline["imports"]["matching"], 595)
        self.assertEqual(load("qcacld3-all-source-chain-mask")["matching"], 792)
        for k in ("hardware_tested", "installed", "signed", "complete_equivalence"):
            self.assertFalse(s[k])


if __name__ == "__main__":
    unittest.main()
