#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Regression tests for standalone BTF layout comparison."""
from pathlib import Path
import struct
import tempfile
import unittest

from compare_btf_struct_layouts import BTF


def fixture(endian='<', forward=False, offset=64, width=3):
    strings = b'\0int\0other\0sample\0x\0p\0'
    names = {s.decode(): strings.index(s + b'\0') for s in
             (b'int', b'other', b'sample', b'x', b'p')}

    def pack(fmt, *values):
        return struct.pack(endian + fmt, *values)

    def header(name, kind, size, count=0, flag=0):
        return pack('III', names.get(name, 0), (kind << 24) | (flag << 31) | count, size)

    types = header('int', 1, 4) + pack('I', 32)
    types += header('other', 7 if forward else 4, 0 if forward else 4)
    types += header('', 2, 2)
    types += header('sample', 4, 16, 2, 1)
    types += pack('III', names['x'], 1, width << 24)
    types += pack('III', names['p'], 3, offset)
    return (pack('HBBIIIII', 0xeb9f, 1, 0, 24, 0, len(types), len(types), len(strings))
            + types + strings)


class LayoutTests(unittest.TestCase):
    def layout(self, content):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'test.btf'
            path.write_bytes(content)
            return BTF(path).layouts('sample')

    def test_forward_and_endianness(self):
        self.assertEqual(self.layout(fixture()), self.layout(fixture('>', forward=True)))

    def test_offset_and_bitfield(self):
        original = self.layout(fixture())
        self.assertNotEqual(original, self.layout(fixture(offset=72)))
        self.assertNotEqual(original, self.layout(fixture(width=4)))

    def test_invalid_header(self):
        with self.assertRaises(ValueError):
            self.layout(b'not BTF')


if __name__ == '__main__':
    unittest.main()
