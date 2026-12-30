# SPDX-License-Identifier: GPL-2.0-only
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location(
    "compare_unlinked", Path(__file__).resolve().parents[1] / "tools/compare_unlinked_module_symbols.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class SymbolInventoryTests(unittest.TestCase):
    def test_difference(self):
        self.assertEqual(MODULE.difference({"a", "b"}, {"b", "c"}), {
            "stock_count": 2, "candidate_count": 2, "stock_only": ["a"], "candidate_only": ["c"]})

    @patch.object(MODULE, "output")
    def test_export_marker_formats(self, output):
        output.return_value = (
            "00000000 r __export_symbol_alpha\n00000000 r __ksymtab_beta\n"
            "00000000 r __ksymtab_strings\n00000000 T unrelated\n")
        self.assertEqual(MODULE.object_exports(Path("module.o")), {"alpha", "beta"})


if __name__ == "__main__":
    unittest.main()
