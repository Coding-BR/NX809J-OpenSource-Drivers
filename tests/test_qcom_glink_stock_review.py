# SPDX-License-Identifier: GPL-2.0-only
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from compare_symbol_order_runtime import identical_data_layout


class FakeElf:
    def __init__(self, data, symbols):
        self.data, self.symbols = data, symbols

    def get_section_index(self, name):
        return 1

    def get_section_by_name(self, name):
        if name == ".symtab":
            return self
        return self

    def iter_symbols(self):
        for name, offset, size in self.symbols:
            yield Symbol(name, offset, size)

    def data(self):
        return self.data


class Symbol(dict):
    def __init__(self, name, offset, size):
        super().__init__(st_shndx=1, st_value=offset, st_size=size,
                         st_info={"type": "STT_OBJECT"})
        self.name = name


class GlinkStockReviewTests(unittest.TestCase):
    def test_identical_layout_requires_bytes_and_symbol_positions(self):
        class Section(FakeElf):
            def data(self):
                return self.blob

            def __init__(self, blob, symbols):
                self.blob, self.symbols = blob, symbols
        a = Section(b"ab", [("x", 0, 1)])
        self.assertTrue(identical_data_layout(a, Section(b"ab", [("x", 0, 1)]), ".rodata"))
        self.assertFalse(identical_data_layout(a, Section(b"ac", [("x", 0, 1)]), ".rodata"))
        self.assertFalse(identical_data_layout(a, Section(b"ab", [("x", 1, 1)]), ".rodata"))

    def test_evidence_keeps_safe_variant_separate(self):
        def load(name):
            return json.loads((ROOT / "validation" / (name + ".json")).read_text())
        report = load("qcom-glink-stock-review-report")
        runtime = load("qcom-glink-stock-review-runtime")
        repeated = load("qcom-glink-stock-review-reproducibility")
        simulation = load("qcom-glink-stock-vs-safe-arm64")
        self.assertTrue(runtime["match"])
        self.assertEqual(report["matching_function_bytes"], 50)
        self.assertEqual(repeated["independent_build_sha256"], [report["candidate_sha256"]] * 2)
        self.assertEqual(simulation["stock_sha256"], report["candidate_sha256"])
        self.assertEqual(simulation["corrected_out_of_bounds_results"], 1221)
        self.assertEqual(simulation["unexpected_differences"], 0)
        self.assertFalse(report["device_installation"])


if __name__ == "__main__":
    unittest.main()
