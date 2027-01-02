# SPDX-License-Identifier: GPL-2.0-only
import hashlib
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "drivers/mem_buf/source/drivers/soc/qcom/mem_buf"


def private_definition(text):
    match = re.search(r"struct mem_buf_vmperm\s*\{[^}]*\};", text, re.S)
    if not match:
        raise ValueError("Private type definition missing")
    return match.group()


class MemBufPrivateTypeTests(unittest.TestCase):
    def test_private_definition_preserved(self):
        original = ROOT / "candidates/boot/mem_buf_dev/drivers/soc/qcom/mem_buf/mem-buf-dev.h"
        self.assertEqual(private_definition(original.read_text()),
                         private_definition((DIRECTORY / "mem-buf-vmperm.h").read_text()))

    def test_public_header_keeps_type_opaque(self):
        public = (DIRECTORY / "mem-buf-dev.h").read_text()
        self.assertIn("struct mem_buf_vmperm;", public)
        self.assertNotRegex(public, r"struct mem_buf_vmperm\s*\{")
        self.assertNotIn('#include "mem-buf-vmperm.h"', public)

    def test_source_and_derived_origins_are_pinned(self):
        plan = json.loads((ROOT / "references/nx809j-mem-buf/sources.json").read_text())
        def digest(path):
            return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        for entry in plan["files"]:
            self.assertEqual(digest(entry["path"]), entry["sha256"])
            if entry.get("derived_from"):
                origin = entry["derived_from"]
                self.assertEqual(digest(origin["repository_path"]), origin["sha256"])
        self.assertEqual(digest("drivers/mem_buf/Kbuild"), plan["kbuild_sha256"])


if __name__ == "__main__":
    unittest.main()
