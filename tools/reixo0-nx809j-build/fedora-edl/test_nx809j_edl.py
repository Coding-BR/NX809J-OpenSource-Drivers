import hashlib
from pathlib import Path
import struct
import tempfile
import unittest
import zlib
import nx809j_edl as n


def gpt(names):
    raw = bytearray(64 * n.SECTOR)
    table = bytearray(128 * 128)
    for i, name in enumerate(names):
        offset = i * 128
        table[offset:offset + 16] = bytes([i + 1]) * 16
        struct.pack_into("<QQ", table, offset + 32, 10 + i * 10, 19 + i * 10)
        encoded = name.encode("utf-16le")
        table[offset + 56:offset + 56 + len(encoded)] = encoded
    raw[2 * n.SECTOR:2 * n.SECTOR + len(table)] = table
    hdr = bytearray(n.SECTOR)
    hdr[:8] = b"EFI PART"
    struct.pack_into("<II", hdr, 8, 0x10000, 92)
    struct.pack_into("<QQQQ", hdr, 24, 1, 1000, 10, 990)
    struct.pack_into("<QIII", hdr, 72, 2, 128, 128, zlib.crc32(table))
    struct.pack_into("<I", hdr, 16, zlib.crc32(hdr[:92]))
    raw[n.SECTOR:2 * n.SECTOR] = hdr
    return raw


class Tests(unittest.TestCase):
    def test_gpt(self):
        raw = gpt(["boot_a", "boot_b", "userdata"])
        parts = n.parse_gpt(raw, 2)
        self.assertEqual(n.unique(parts, "userdata")["lun"], 2)
        raw[2 * n.SECTOR + 50] ^= 1
        with self.assertRaises(ValueError):
            n.parse_gpt(raw, 2)

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            n.unique([{"name": "userdata"}] * 2, "userdata")

    def test_sparse(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.img"
            block = 4096
            payload = b"ABCD" * (block // 4)
            head = struct.pack("<IHHHHIIII", 0xed26ff3a, 1, 0, 28, 12, block, 2, 2, 0)
            path.write_bytes(head + struct.pack("<HHII", 0xcac1, 0, 1, 12 + block)
                             + payload + struct.pack("<HHII", 0xcac2, 0, 1, 16) + b"WXYZ")
            size, digest = n.sparse_info(path, True)
            self.assertEqual(size, 8192)
            self.assertEqual(digest, hashlib.sha256(payload + b"WXYZ" * (block // 4)).hexdigest())
            path.write_bytes(path.read_bytes()[:-1])
            with self.assertRaises(ValueError):
                n.sparse_info(path)


if __name__ == "__main__":
    unittest.main()
