# SPDX-License-Identifier: GPL-2.0-only
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "offline_index", ROOT / "tools/build_offline_progress_index.py")
INDEX = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INDEX)


class SourceProbeIndexTests(unittest.TestCase):
    def test_indexes_only_matching_partial_probe(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = root / "validation/probe/report.json"
            report.parent.mkdir(parents=True)
            stock, candidate = "a" * 64, "b" * 64
            report.write_text(json.dumps({"state": "source_probe_only",
                                          "stock_sha256": stock,
                                          "candidate_object_sha256": candidate}))
            (root / "validation/source-probe-index.json").write_text(
                json.dumps(["validation/probe/report.json"]))
            self.assertEqual(INDEX.load_source_probes(root, {stock: "driver"}),
                             [(stock, "partial_report", "validation/probe/report.json")])
            with self.assertRaises(ValueError):
                INDEX.load_source_probes(root, {})

    def test_rejects_paths_outside_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "validation").mkdir()
            (root / "validation/source-probe-index.json").write_text(
                json.dumps(["../report.json"]))
            with self.assertRaises(ValueError):
                INDEX.load_source_probes(root, {})


if __name__ == "__main__":
    unittest.main()
