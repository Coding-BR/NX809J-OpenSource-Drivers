#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
import unittest

from audit_arm64_function_differences import readonly_cstring_identity


class ReadonlyStringTests(unittest.TestCase):
    def test_bounded_content(self):
        self.assertEqual(readonly_cstring_identity(b"\0fastrpc\0", 1, set()),
                         ("rodata_cstring", b"fastrpc".hex()))
        self.assertIsNone(readonly_cstring_identity(b"\0fastrpc\0", 2, set()))
        self.assertIsNone(readonly_cstring_identity(b"abc", 0, set()))
        self.assertIsNone(readonly_cstring_identity(b"ab\x01\0", 0, set()))
        self.assertIsNone(readonly_cstring_identity(b"x" * 256 + b"\0", 0, set()))
        self.assertIsNone(readonly_cstring_identity(b"\0fastrpc\0", 1, {0}))
        self.assertIsNone(readonly_cstring_identity(b"\0fastrpc\0", 1, {7}))


if __name__ == "__main__":
    unittest.main()
