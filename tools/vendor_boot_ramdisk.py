#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read and edit a single legacy-LZ4 ramdisk in a vendor_boot v4 image.

Only the unverified boot payload is returned. AVB must be rebuilt separately.
No device access is performed.
"""
from dataclasses import dataclass
import hashlib
import struct
import subprocess


def sha(data):
    return hashlib.sha256(data).hexdigest()


def align(n, size):
    return (n + size - 1) // size * size


def decompress(data):
    if not data.startswith(bytes.fromhex("02214c18")):
        raise ValueError("Expected legacy LZ4 ramdisk")
    return subprocess.run(["lz4", "-dc"], input=data, stdout=subprocess.PIPE,
                          check=True).stdout


def compress(data):
    result = subprocess.run(["lz4", "-l", "-12", "-c"], input=data,
                            stdout=subprocess.PIPE, check=True).stdout
    if decompress(result) != data:
        raise ValueError("LZ4 round-trip mismatch")
    return result


@dataclass
class Entry:
    name: str
    header: int
    start: int
    end: int
    next: int
    mode: int
    uid: int
    gid: int


def entries(data):
    pos = 0
    result = []
    while True:
        if data[pos:pos + 6] != b"070701":
            raise ValueError("Expected newc header at " + str(pos))
        fields = [int(data[pos + 6 + i * 8:pos + 14 + i * 8], 16)
                  for i in range(13)]
        size, namesize = fields[6], fields[11]
        if not namesize or pos + 110 + namesize > len(data):
            raise ValueError("Invalid newc name")
        name = data[pos + 110:pos + 110 + namesize]
        if not name.endswith(b"\0"):
            raise ValueError("Unterminated newc name")
        name = name[:-1].decode("utf-8")
        start = align(pos + 110 + namesize, 4)
        end = start + size
        nxt = align(end, 4)
        if nxt > len(data) or any(data[end:nxt]):
            raise ValueError("Invalid newc data or padding")
        if name == "TRAILER!!!":
            if size or any(data[nxt:]):
                raise ValueError("Unexpected data after newc trailer")
            return result
        result.append(Entry(name, pos, start, end, nxt, fields[1], fields[2], fields[3]))
        pos = nxt


def unique(data, name):
    matches = [e for e in entries(data) if e.name == name]
    if len(matches) != 1:
        raise ValueError("Expected one archive entry for " + name)
    return matches[0]


def replace(data, name, payload):
    e = unique(data, name)
    if e.mode & 0o170000 != 0o100000:
        raise ValueError("Target is not a regular file")
    header = bytearray(data[e.header:e.start])
    header[54:62] = f"{len(payload):08x}".encode()
    result = (data[:e.header] + header + payload
              + b"\0" * (align(len(payload), 4) - len(payload)) + data[e.next:])
    result += b"\0" * (align(len(result), 512) - len(result))
    before = [(x.name, x.mode, x.uid, x.gid, data[x.start:x.end])
              for x in entries(data)]
    after = [(x.name, x.mode, x.uid, x.gid, result[x.start:x.end])
             for x in entries(result)]
    expected = [(n, m, u, g, payload if n == name else b)
                for n, m, u, g, b in before]
    if after != expected:
        raise ValueError("Archive content or metadata changed unexpectedly")
    return result


@dataclass
class VendorBoot:
    header: bytes
    ramdisk: bytes
    dtb: bytes
    table: bytes
    bootconfig: bytes
    page: int
    original_size: int

    def rebuild(self, ramdisk):
        h = bytearray(self.header)
        struct.pack_into("<I", h, 24, len(ramdisk))
        table = bytearray(self.table)
        struct.pack_into("<I", table, 0, len(ramdisk))
        result = bytearray(h)
        for part in (ramdisk, self.dtb, table, self.bootconfig):
            result.extend(part)
            result.extend(b"\0" * (align(len(part), self.page) - len(part)))
        return bytes(result)


def read(path, original_size):
    with open(path, "rb") as f:
        h = f.read(4096)
        magic, version, page, _, _, ramdisk_size = struct.unpack_from("<8s5I", h)
        header_size, dtb_size, _, table_size, count, entry_size, config_size = (
            struct.unpack_from("<IIQ4I", h, 2096))
        if (magic, version, page, header_size, count, entry_size, table_size) != (
                b"VNDRBOOT", 4, 4096, 2128, 1, 108, 108):
            raise ValueError("Only v4 with one 108-byte ramdisk entry is supported")
        def section(size):
            part = f.read(size)
            padding = f.read(align(size, page) - size)
            if len(part) != size or any(padding):
                raise ValueError("Truncated section or nonzero padding")
            return part
        ramdisk = section(ramdisk_size)
        dtb = section(dtb_size)
        table = section(table_size)
        config = section(config_size)
        if struct.unpack_from("<II", table) != (ramdisk_size, 0):
            raise ValueError("Unexpected ramdisk table")
        if f.tell() != original_size:
            raise ValueError("Unexpected unverified payload size")
    return VendorBoot(h, ramdisk, dtb, table, config, page, original_size)
