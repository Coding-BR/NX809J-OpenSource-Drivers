# SPDX-License-Identifier: GPL-2.0-only
import unittest

from tools.probe_msm_eva_private_tables import forward_tables


class PrivateTableTests(unittest.TestCase):
    def test_only_selected_definitions_are_forwarded(self):
        original = "struct clock_info { int x; };\nstruct bus_info { int y; };\n"
        result = forward_tables(original, ("clock_info",))
        self.assertEqual(result, "struct clock_info;\nstruct bus_info { int y; };\n")
        self.assertEqual(forward_tables(original, ()), original)

    def test_missing_or_duplicate_definition_is_rejected(self):
        for text in ("struct other { int x; };", "struct x { int a; };\nstruct x { int b; };"):
            with self.assertRaises(ValueError):
                forward_tables(text, ("x",))


if __name__ == "__main__":
    unittest.main()
