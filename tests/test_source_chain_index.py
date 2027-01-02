# SPDX-License-Identifier: GPL-2.0-only
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("offline_index", ROOT / "tools/build_offline_progress_index.py")
INDEX = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INDEX)


class SourceChainIndexTests(unittest.TestCase):
    def test_requires_direct_crc_difference_and_complete_function_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = root / "validation/chain/report.json"
            report.parent.mkdir(parents=True)
            stock = "a" * 64
            data = {"state": "partial_diagnostic", "stock_sha256": stock, "candidate_sha256": "b" * 64,
                    "normalized_runtime_match": True, "function_count": 3, "matching_raw_functions": 3,
                    "import_crc_differences": {"symbol": {"stock": "0x1", "source": "0x2"}}}
            report.write_text(json.dumps(data))
            (root / "validation/source-chain-index.json").write_text(json.dumps(["validation/chain/report.json"]))
            self.assertEqual(INDEX.load_source_chain_reviews(root, {stock: "module"}),
                             [(stock, "source_linked_crc_mismatch", "validation/chain/report.json")])
            for change in ({"matching_raw_functions": 2}, {"import_crc_differences": {}},
                           {"normalized_runtime_match": False}):
                report.write_text(json.dumps({**data, **change}))
                with self.assertRaises(ValueError):
                    INDEX.load_source_chain_reviews(root, {stock: "module"})

    def test_rejects_path_outside_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "validation").mkdir()
            (root / "validation/source-chain-index.json").write_text('["../report.json"]')
            with self.assertRaises(ValueError):
                INDEX.load_source_chain_reviews(root, {})


if __name__ == "__main__":
    unittest.main()
