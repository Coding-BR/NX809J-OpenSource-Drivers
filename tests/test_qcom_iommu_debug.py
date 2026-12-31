import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-qcom-iommu-debug"
EVIDENCE = ROOT / "validation/qcom-iommu-debug-source"


def load(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class QcomIommuDebugTests(unittest.TestCase):
    def test_pinned_sources(self):
        plan = load(REF / "sources.json")
        for entry in plan["files"]:
            self.assertEqual(sha(ROOT / entry["path"]), entry["sha256"])
            if "upstream_path" in entry:
                self.assertEqual(sha(ROOT / entry["upstream_path"]), entry["upstream_sha256"])
                self.assertIn(plan["upstream_revision"], entry["url"])
        self.assertEqual(sha(REF / "adaptation.patch"), plan["patch_sha256"])
        self.assertEqual(sha(ROOT / "drivers/qcom-iommu-debug/Kbuild"), plan["kbuild_sha256"])

    @unittest.skipUnless(shutil.which("patch"), "patch is required")
    def test_patch_replays(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            entries = [e for e in load(REF / "sources.json")["files"] if "upstream_path" in e]
            for entry in entries:
                shutil.copyfile(ROOT / entry["upstream_path"], folder / Path(entry["path"]).name)
            subprocess.run(["patch", "--batch", "--forward", "-p1", "-i", str(REF / "adaptation.patch")],
                           cwd=folder, check=True, capture_output=True)
            for entry in entries:
                self.assertEqual(sha(folder / Path(entry["path"]).name), entry["sha256"])

    def test_offline_evidence(self):
        report = load(ROOT / "validation/qcom-iommu-debug-source-candidate.json")
        self.assertFalse(report["device_test"])
        self.assertFalse(report["signed"])
        self.assertTrue(report["normalized_runtime_match"])
        self.assertEqual(report["matching_import_crcs"], 83)
        self.assertEqual(load(EVIDENCE / "compare_arm64_function_branches.json")["raw_matches"], 36)
        versions = load(EVIDENCE / "compare_module_versions.json")["imports"]
        self.assertEqual(versions["candidate_count"], 83)
        self.assertFalse(versions["crc_differences"])
        self.assertFalse(versions["stock_only"] or versions["candidate_only"])
        self.assertTrue(load(EVIDENCE / "compare_module_runtime.json")["match"])
        self.assertTrue(load(EVIDENCE / "repeat.json")["normalized_runtime_match"])


if __name__ == "__main__":
    unittest.main()
