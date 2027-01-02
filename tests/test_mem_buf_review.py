import hashlib
import json
from pathlib import Path
import unittest

from tools.build_offline_progress_index import classify

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-mem-buf"
EVIDENCE = ROOT / "validation/mem-buf-source"


def load(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class MemBufReviewTests(unittest.TestCase):
    def test_source_pins(self):
        plan = load(REF / "sources.json")
        self.assertEqual(sha(ROOT / "drivers/mem_buf/Kbuild"), plan["kbuild_sha256"])
        for entry in plan["files"]:
            self.assertEqual(sha(ROOT / entry["path"]), entry["sha256"])
            if "repository_path" in entry:
                self.assertEqual(sha(ROOT / entry["repository_path"]), entry["sha256"])
            elif "derived_from" in entry:
                origin = entry["derived_from"]
                self.assertEqual(sha(ROOT / origin["repository_path"]), origin["sha256"])
            else:
                self.assertIn(plan["upstream_revision"], entry["url"])

    def test_partial_abi_is_not_promoted(self):
        report = load(ROOT / "validation/mem-buf-source-review-candidate.json")
        versions = load(EVIDENCE / "compare_module_versions.json")
        self.assertEqual(report["state"], "partial_offline")
        self.assertEqual(classify(report), "partial_report")
        self.assertFalse(report["signed"] or report["device_test"])
        self.assertTrue(report["normalized_runtime_match"])
        self.assertEqual(report["raw_function_matches"], 39)
        self.assertEqual(load(EVIDENCE / "compare_arm64_function_branches.json")["raw_matches"], 39)
        self.assertEqual(len(versions["imports"]["matching"]), 123)
        self.assertFalse(versions["imports"]["crc_differences"])
        self.assertEqual(len(versions["exports"]["matching"]), 5)
        self.assertEqual(versions["exports"]["crc_differences"], {
            "prepare_altmap": {"stock": "0x84156a8a", "candidate": "0xa68c6fd7"}})
        self.assertTrue(load(EVIDENCE / "export-classes.json")["match"])
        self.assertTrue(load(EVIDENCE / "compare_module_runtime.json")["match"])
        self.assertTrue(load(EVIDENCE / "repeat.json")["normalized_runtime_match"])
        providers = load(EVIDENCE / "providers.json")["providers"]
        self.assertEqual({k: len(v["imports"]) for k, v in providers.items()},
                         {"mem_buf_dev": 35, "mem_buf_msgq": 10, "vmlinux": 78})


if __name__ == "__main__":
    unittest.main()
