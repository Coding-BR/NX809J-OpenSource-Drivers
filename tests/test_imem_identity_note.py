# SPDX-License-Identifier: GPL-2.0-only
import struct
import unittest
from tools.collect_zte_imem_info_identity import build_id


class BuildIdTests(unittest.TestCase):
    def test_valid_padded_note(self):
        note = struct.pack("<III", 4, 3, 3) + b"GNU\0" + b"abc\0"
        self.assertEqual(build_id(note), "616263")

    def test_reject_invalid_notes(self):
        valid = struct.pack("<III", 4, 4, 3) + b"GNU\0abcd"
        for note in (b"", valid[:16], valid + b"x",
                     valid.replace(b"GNU", b"BAD"), struct.pack("<III", 4, 4, 2) + b"GNU\0abcd"):
            with self.subTest(note=note), self.assertRaises(ValueError):
                build_id(note)


if __name__ == "__main__":
    unittest.main()
