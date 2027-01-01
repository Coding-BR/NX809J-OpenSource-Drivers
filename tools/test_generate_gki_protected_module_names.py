#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Test the ARM64 list transformation without executing Starlark."""
import unittest

from generate_gki_protected_module_names import generate, LISTS


class ProtectedNamesTests(unittest.TestCase):
    def fixture(self, override=None):
        values = [["drivers/a.ko"], ["drivers/b.ko"], ["lib/kunit.ko"],
                  ["lib/test.ko"], ["drivers/clk/test.ko"], ["drivers/a.ko"]]
        if override is not None:
            values[1] = override
        return "\n".join(f"{name} = {value!r}" for name, value in zip(LISTS, values))

    def test_order_and_exclusion(self):
        self.assertEqual(generate(self.fixture()),
                         ["drivers/b", "drivers/clk/test", "lib/kunit", "lib/test"])

    def test_invalid_paths(self):
        with self.assertRaises(ValueError):
            generate(self.fixture(["../outside.ko"]))

    def test_missing_list(self):
        with self.assertRaises(ValueError):
            generate("_COMMON_GKI_MODULES_LIST = []")


if __name__ == "__main__":
    unittest.main()
