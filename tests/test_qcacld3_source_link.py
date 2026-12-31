# SPDX-License-Identifier: GPL-2.0-only
import collections
import hashlib
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "validation"


def load(name):
    return json.loads((V / ("qcacld3-source-link-" + name + ".json")).read_text())


class Qcacld3SourceLinkEvidence(unittest.TestCase):
    def test_provider_accounting(self):
        summary = load("summary")
        providers = load("providers")
        counts = collections.Counter(s["state"] for s in providers["symbols"].values())
        self.assertEqual(dict(counts), summary["provider_counts"])
        self.assertEqual(dict(counts), providers["counts"])
        self.assertEqual(sum(counts.values()), 595)
        self.assertEqual(counts["stock_diagnostic"], 31)
        stock = collections.Counter(s["owner"] for s in providers["symbols"].values()
                                    if s["state"] == "stock_diagnostic")
        self.assertEqual(stock, {"ipam": 28, "rproc_qcom_common": 2, "sched-walt": 1})
        self.assertEqual(providers["stock_sha256"], summary["stock_sha256"])

    def test_kernel_manifest(self):
        path = ROOT / "references/nx809j-qcacld3-source-link/kernel-objects.json"
        rows = json.loads(path.read_text())
        self.assertEqual(len(rows), 140)
        symbols = [name for row in rows.values() for name in row["symbols"]]
        self.assertEqual(len(symbols), 429)
        self.assertEqual(len(set(symbols)), 429)
        for obj, row in rows.items():
            self.assertTrue(obj.endswith(".o"))
            for item in [row, *row.get("included_sources", {}).values()]:
                self.assertRegex(item["sha256"], r"^[0-9a-f]{64}$")
                self.assertTrue(item["upstream_url"].startswith("https://"))
            for crc in row["symbols"].values():
                self.assertRegex(crc, r"^0x[0-9a-f]{8}$")

    def test_partial_cfg_and_candidate(self):
        summary, cfg, baseline = load("summary"), load("cfg80211"), load("baseline")
        self.assertEqual(len(cfg["symbols"]), 43)
        self.assertEqual(sum(s["direct_match"] for s in cfg["symbols"].values()), 42)
        self.assertEqual(cfg["resolved_matches"], 43)
        self.assertEqual(cfg["bitrate_table_proof"]["bytes"], 48)
        self.assertTrue(cfg["symbols"]["cfg80211_calculate_bitrate"]["table_resolved_match"])
        self.assertEqual(sum(s["kcfi_match"] for s in cfg["symbols"].values()), 43)
        self.assertEqual(sorted(n for n, s in cfg["symbols"].items() if not (s["direct_match"] or s["table_resolved_match"])),
                         summary["cfg80211_unresolved"])
        self.assertEqual(baseline["candidate_sha256"], summary["candidate_sha256"])
        self.assertEqual(baseline["imports"]["matching"], 595)
        self.assertEqual(load("chain-mask")["matching"], 792)
        repro = load("reproduction")
        self.assertEqual(repro["import_crc_matches"], summary["import_crc_matches"])
        self.assertEqual(repro["direct_reference_function_names"], summary["direct_reference_function_names"])
        self.assertEqual(repro["synthetic_chain_mask_matches"], summary["synthetic_chain_mask_matches"])
        self.assertFalse(repro["hardware_tested"])
        for key in ("hardware_tested", "signed", "installed", "complete_equivalence"):
            self.assertFalse(summary[key])
        manifest = ROOT / "references/nx809j-wireless-stack/sources.json"
        self.assertEqual(hashlib.sha256(manifest.read_bytes()).hexdigest(),
                         cfg["source_manifest_sha256"])


if __name__ == "__main__":
    unittest.main()
