"""Fixed-width constant identity must exclude relocated and invalid ranges."""
import importlib.util
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))


@unittest.skipUnless(importlib.util.find_spec("elftools"), "pyelftools unavailable")
class MergeConstantsTest(unittest.TestCase):
    def test_identity_and_offset(self):
        from audit_arm64_function_differences import merge_constant_identity
        self.assertEqual(merge_constant_identity(b"abcdefgh", 4, 5, set()), ("65666768", 1))
        self.assertIsNone(merge_constant_identity(b"abcdefgh", 4, 5, {6}))
        self.assertIsNotNone(merge_constant_identity(b"abcdefgh", 4, 5, {1}))
        self.assertIsNone(merge_constant_identity(b"abc", 4, 1, set()))
        self.assertIsNone(merge_constant_identity(b"abcd", 4, 4, set()))
        self.assertIsNone(merge_constant_identity(b"abcd", 0, 0, set()))
