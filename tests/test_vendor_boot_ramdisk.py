#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from vendor_boot_ramdisk import align, entries, read, replace, unique


def entry(name, data, mode=0o100644):
    name = name.encode() + b"\0"
    fields = [1, mode, 0, 0, 1, 123, len(data), 0, 0, 0, 0, len(name), 0]
    header = b"070701" + b"".join(f"{n:08x}".encode() for n in fields)
    head = header + name
    head += b"\0" * (align(len(head), 4) - len(head))
    return head + data + b"\0" * (align(len(data), 4) - len(data))


class RamdiskTests(unittest.TestCase):
    def setUp(self):
        self.archive = (entry("lib/modules/target.ko", b"old")
                        + entry("other", b"keep")
                        + entry("TRAILER!!!", b"", 0))

    def test_replace_preserves_other_content(self):
        result = replace(self.archive, "lib/modules/target.ko", b"new payload")
        target = unique(result, "lib/modules/target.ko")
        other = unique(result, "other")
        self.assertEqual(result[target.start:target.end], b"new payload")
        self.assertEqual(result[other.start:other.end], b"keep")
        self.assertEqual((target.mode, target.uid, target.gid), (0o100644, 0, 0))

    def test_duplicate_and_truncated_entries_rejected(self):
        duplicate = entry("other", b"x") + self.archive
        with self.assertRaises(ValueError):
            unique(duplicate, "other")
        with self.assertRaises(ValueError):
            entries(self.archive[:80])

    def test_non_regular_target_rejected(self):
        archive = entry("link", b"target", 0o120777) + entry("TRAILER!!!", b"", 0)
        with self.assertRaises(ValueError):
            replace(archive, "link", b"new")

    def test_v4_layout_roundtrip(self):
        page = 4096
        header = bytearray(page)
        struct.pack_into("<8s5I", header, 0, b"VNDRBOOT", 4, page, 0, 0, 3)
        struct.pack_into("<IIQ4I", header, 2096, 2128, 2, 0, 108, 1, 108, 2)
        table = bytearray(108)
        struct.pack_into("<III", table, 0, 3, 0, 1)
        payload = bytes(header)
        for part in (b"ram", b"dt", table, b"bc"):
            payload += part + b"\0" * (align(len(part), page) - len(part))
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / "boot.img"
            image.write_bytes(payload)
            parsed = read(image, len(payload))
            self.assertEqual(parsed.rebuild(b"ram"), payload)
            image.write_bytes(parsed.rebuild(b"longer ramdisk"))
            updated = read(image, image.stat().st_size)
            self.assertEqual((updated.ramdisk, updated.dtb, updated.bootconfig),
                             (b"longer ramdisk", b"dt", b"bc"))


if __name__ == "__main__":
    unittest.main()
