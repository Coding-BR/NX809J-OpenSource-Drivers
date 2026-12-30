# SPDX-License-Identifier: GPL-2.0-only
import hashlib
import importlib.util
from pathlib import Path
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools/prepare_verified_stock_union.py"
SPEC = importlib.util.spec_from_file_location("prepare_verified_stock_union", TOOL)
UNION = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(UNION)


def entry(name, data, mode=0o100644, checksum=False):
    name = name.encode() + b"\0"
    fields = [1, mode, 0, 0, 1, 0, len(data), 0, 0, 0, 0, len(name),
              sum(data) & 0xffffffff if checksum else 0]
    header = (b"070702" if checksum else b"070701") + b"".join(
        f"{value:08x}".encode() for value in fields)
    prefix = header + name
    prefix += b"\0" * (-len(prefix) % 4)
    result = prefix + data
    return result + b"\0" * (-len(result) % 4)


class StockUnionTests(unittest.TestCase):
    def test_entries_and_padding(self):
        data = entry("lib/modules/test.ko", b"abc", checksum=True)
        data += entry("TRAILER!!!", b"") + b"\0" * 32
        self.assertEqual(list(UNION.cpio_entries(data))[0],
                         ("lib/modules/test.ko", 0o100644, b"abc"))
        self.assertEqual(UNION.digest(b"abc"), hashlib.sha256(b"abc").hexdigest())

    def test_corrupt_checksum_is_rejected(self):
        data = bytearray(entry("test.ko", b"abc", checksum=True))
        data[data.index(b"abc")] ^= 1
        with self.assertRaises(ValueError):
            list(UNION.cpio_entries(bytes(data)))

    def test_truncated_entry_and_bad_image_are_rejected(self):
        with self.assertRaises(ValueError):
            list(UNION.cpio_entries(entry("test.ko", b"abc")[:-4]))
        with self.assertRaises(ValueError):
            list(UNION.ramdisk_fragments(b"invalid"))


if __name__ == "__main__":
    unittest.main()
