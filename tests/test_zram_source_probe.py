import difflib
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-zram-source-probe"
EVIDENCE = ROOT / "validation/zram-oneplus-source-probe"


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ZramSourceProbeTests(unittest.TestCase):
    def test_pinned_sources_and_port_patch(self):
        for entry in load(REF / "sources.json"):
            self.assertEqual(digest(ROOT / entry["path"]), entry["sha256"])
            if "upstream_local_path" in entry:
                self.assertEqual(digest(ROOT / entry["upstream_local_path"]), entry["source_sha256"])
        upstream = ROOT / "variants/oneplus-reference/zram-94d8/zram_drv.c"
        port = ROOT / "variants/nx809j-zram-port/zram_drv.c"
        patch = "".join(difflib.unified_diff(
            upstream.read_text().splitlines(keepends=True), port.read_text().splitlines(keepends=True),
            fromfile="a/zram_drv.c", tofile="b/zram_drv.c"))
        self.assertEqual(patch, (REF / "port.patch").read_text())

    def test_partial_evidence_is_consistent(self):
        report = load(ROOT / "validation/zram-oneplus-source-probe-candidate.json")
        functions = load(EVIDENCE / "functions.json")
        self.assertEqual(report["state"], "partial_diagnostic")
        self.assertFalse(report["device_test"])
        self.assertFalse(report["normalized_runtime_match"])
        self.assertEqual(len(functions), report["function_count"])
        normalized = sum(bool(v["stock"] and v["candidate"] and v["direct_external_branches_match"]
                              and v["stock"]["normalized_internal_calls_sha256"]
                              == v["candidate"]["normalized_internal_calls_sha256"])
                         for v in functions.values())
        self.assertEqual(normalized, report["matching_normalized_internal_functions"])
        self.assertEqual(report["matching_import_crcs"],
                         sum(report["provider_counts"].values()))
        self.assertEqual(report["module_provider_states"]["qpace_drv"], "partial_diagnostic")
        self.assertEqual(report["module_provider_states"]["zsmalloc"], "offline_source_match")

    def test_provider_references_are_pinned(self):
        config = load(REF / "diagnostic.json")
        self.assertFalse(config["require_source_match"])
        for provider in config["source_providers"]:
            ref = ROOT / "references" / provider["reference"]
            self.assertTrue((ref / "diagnostic.json").is_file())
            for entry in load(ref / "sources.json"):
                self.assertEqual(digest(ROOT / entry["path"]), entry["sha256"])
        for entry in load(REF / "kernel-providers.json"):
            self.assertTrue(entry["source_url"])
            self.assertTrue(entry["revision"])
            self.assertTrue(entry["license"])

    def test_offline_emulation_evidence(self):
        report = load(ROOT / "validation/zram-oneplus-source-probe-candidate.json")
        for filename in ("add-emulation.json", "backing-emulation.json"):
            evidence = load(EVIDENCE / filename)
            self.assertEqual(evidence["candidate_sha256"], report["candidate_sha256"])
            self.assertEqual(evidence["stock_sha256"], report["stock_sha256"])
            self.assertEqual(evidence["layout_sha256"], digest(REF / "layout.json"))
            self.assertFalse(evidence["device_tested"])
        creation = load(EVIDENCE / "add-emulation.json")
        backing = load(EVIDENCE / "backing-emulation.json")
        self.assertEqual(creation["matching_sequences"], creation["total_sequences"])
        self.assertEqual(backing["matching_cases"], 8)
        self.assertFalse(backing["cases"]["zero_size"]["equal"])
        self.assertEqual(backing["cases"]["zero_size"]["candidate"]["return"], -22)


if __name__ == "__main__":
    unittest.main()
