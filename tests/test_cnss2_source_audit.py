#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the pinned CNSS2 kernel-object manifest without a kernel checkout."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "references/nx809j-cnss2-source-audit/kernel-objects.json"


class Cnss2SourceManifestTest(unittest.TestCase):
    def test_unique_imports_and_object_paths(self):
        objects = json.loads(MANIFEST.read_text())
        symbols = {}
        self.assertEqual(len(objects), 84)
        for obj, row in objects.items():
            self.assertEqual(Path(row["source"]).with_suffix(".o").as_posix(), obj)
            for name, crc in row["symbols"].items():
                self.assertNotIn(name, symbols)
                self.assertRegex(crc, r"^0x[0-9a-f]{8}$")
                symbols[name] = crc
        self.assertEqual(len(symbols), 224)
        self.assertEqual(symbols["module_layout"], "0xe976b219")

    def test_pinned_source_provenance(self):
        objects = json.loads(MANIFEST.read_text())
        for row in objects.values():
            entries = [row, *row.get("included_sources", {}).values()]
            for entry in entries:
                self.assertRegex(entry["sha256"], r"^[0-9a-f]{64}$")
                self.assertRegex(entry["upstream_url"],
                                 r"^https://raw\.githubusercontent\.com/[^/]+/[^/]+/[0-9a-f]{40}/")
            for src in [row["source"], *row.get("included_sources", {})]:
                self.assertFalse(Path(src).is_absolute())
                self.assertNotIn("..", Path(src).parts)

    def test_recorded_full_source_coverage(self):
        validation = ROOT / "validation"
        providers = json.loads((validation / "cnss2-source-audit-providers.json").read_text())
        summary = json.loads((validation / "cnss2-source-audit-summary.json").read_text())
        self.assertEqual(providers["counts"], {
            "source_built_kernel": 224, "source_built_module_export": 148})
        self.assertEqual(len(providers["symbols"]), 372)
        self.assertEqual(summary["source_import_counts"], providers["counts"])
        self.assertEqual(summary["normalized_functions"], 511)
        self.assertEqual(len(set(summary["build_sha256"])), 1)
        self.assertFalse(summary["hardware_tested"])
        self.assertFalse(summary["signed"])


if __name__ == "__main__":
    unittest.main()
