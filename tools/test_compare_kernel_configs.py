#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Unit tests for kernel configuration comparison."""
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from compare_kernel_configs import compare, read_config


class ConfigComparisonTests(unittest.TestCase):
    def test_plain_and_gzip_values(self):
        content = b'CONFIG_A=y\nCONFIG_B="text"\n# CONFIG_C is not set\n'
        with TemporaryDirectory() as directory:
            plain = Path(directory) / "config"
            compressed = Path(directory) / "config.gz"
            plain.write_bytes(content)
            compressed.write_bytes(gzip.compress(content, mtime=0))
            a, ai = read_config(plain)
            b, bi = read_config(compressed)
            self.assertEqual(a, b)
            self.assertEqual(ai["text_sha256"], bi["text_sha256"])
            self.assertNotEqual(ai["file_sha256"], bi["file_sha256"])

    def test_missing_is_disabled_but_enabled_difference_is_reported(self):
        result = compare({"CONFIG_A": "y", "CONFIG_B": "n"}, {"CONFIG_C": "m"})
        self.assertEqual(set(result["differences"]), {"CONFIG_A", "CONFIG_C"})
        self.assertFalse(result["differences"]["CONFIG_A"]["other_present"])
        self.assertEqual(result["equal_values"], 1)

    def test_duplicate_and_empty_input_are_rejected(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "config"
            for content in ("CONFIG_A=y\n# CONFIG_A is not set\n", "# empty\n"):
                path.write_text(content)
                with self.assertRaises(ValueError):
                    read_config(path)


if __name__ == "__main__":
    unittest.main()
