# SPDX-License-Identifier: GPL-2.0-only
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "validation"
R = ROOT / "references/nx809j-zte-sensor-sensitivity-stock-review"


def report(name):
    return json.loads((V / ("zte-sensor-stock-" + name + ".json")).read_text())


class ZteSensorStockEvidenceTests(unittest.TestCase):
    def test_sources(self):
        for entry in json.loads((R / "sources.json").read_text()):
            self.assertEqual(hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest(),
                             entry["sha256"])
        self.assertEqual(hashlib.sha256((R / "upstream-sensors_sensitivity.c").read_bytes()).hexdigest(),
                         "f3fa3b23942dd462c2dcfe328ec9f915621f576e2ae03dff59a93831ae63ddf3")

    def test_functions_and_runtime(self):
        functions = report("functions")
        self.assertEqual(len(functions), 21)
        for row in functions.values():
            self.assertEqual(row["stock"]["raw_sha256"], row["candidate"]["raw_sha256"])
            self.assertTrue(row["direct_external_branches_match"])
            self.assertTrue(row["indirect_call_count_matches"])
        self.assertTrue(report("runtime")["object_normalized_match"])

    def test_imports_and_metadata(self):
        self.assertEqual(report("source-crcs")["import_count"], 19)
        self.assertEqual(len(report("versions")["imports"]["matching"]), 19)
        self.assertTrue(all(row["match"] for row in report("metadata")["metadata"].values()))

    def test_emulation_and_builds(self):
        self.assertEqual(report("emulation")["cases"], 560)
        self.assertFalse(report("emulation")["differences"])
        builds = report("reproducibility")["clean_build_sha256"]
        self.assertEqual(len(builds), 2)
        self.assertEqual(len(set(builds)), 1)
        self.assertFalse(report("source-candidate")["installed"])


if __name__ == "__main__":
    unittest.main()
