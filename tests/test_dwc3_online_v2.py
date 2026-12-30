import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-dwc3-msm-online-v2"
EVIDENCE = ROOT / "validation/dwc3-msm-online-v2"


def load(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Dwc3OnlineV2Tests(unittest.TestCase):
    def test_pinned_sources(self):
        for entry in load(REF / "sources.json"):
            self.assertEqual(sha(ROOT / entry["path"]), entry["sha256"])

    @unittest.skipUnless(shutil.which("patch"), "patch is required")
    def test_patch_replays(self):
        origin = next(x for x in load(REF / "provenance.json") if x["role"] == "derived")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            shutil.copyfile(ROOT / origin["base"], folder / "dwc3-msm-core.c")
            subprocess.run(["patch", "--batch", "--forward", "-p1", "-i",
                            str(ROOT / origin["patch"])], cwd=folder, check=True,
                           capture_output=True)
            self.assertEqual(sha(folder / "dwc3-msm-core.c"), sha(ROOT / origin["path"]))

    def test_handler_and_versions(self):
        layout = load(EVIDENCE / "handler-layout.json")
        self.assertEqual(layout["candidate_vbus_active_offset"], 746)
        self.assertEqual(layout["stock_x20_byte_stores"], [[168, 746]])
        self.assertEqual(layout["stock_x20_byte_stores"], layout["candidate_x20_byte_stores"])
        self.assertEqual(layout["different_instruction_offsets"], [172])
        self.assertTrue(layout["normalized_internal_calls_match"])
        versions = load(EVIDENCE / "versions.json")
        self.assertEqual(len(versions["imports"]["matching"]), 210)
        self.assertEqual(versions["imports"]["candidate_only"], ["class_destroy"])
        self.assertEqual(len(versions["exports"]["matching"]), 10)

    def test_scope_and_repeat(self):
        report = load(ROOT / "validation/dwc3-msm-online-v2-candidate.json")
        self.assertFalse(report["device_test"])
        self.assertFalse(report["normalized_runtime_match"])
        self.assertTrue(all(x["match"] for x in report["kcfi"].values()))
        functions = load(EVIDENCE / "functions.json")
        shared = [x for x in functions.values() if x["stock"] and x["candidate"]]
        self.assertEqual(sum(x["stock"]["normalized_internal_calls_sha256"] ==
                             x["candidate"]["normalized_internal_calls_sha256"]
                             and x["direct_external_branches_match"] for x in shared), 63)
        repeat = load(EVIDENCE / "reproducibility.json")
        self.assertEqual(repeat["candidate_sha256_first"], repeat["candidate_sha256_repeat"])


if __name__ == "__main__":
    unittest.main()
