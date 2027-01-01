#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check that the reviewed FastRPC constant audit detects altered bytes and relocations."""
import argparse
import json
from pathlib import Path
import struct
import tempfile

from elftools.elf.elffile import ELFFile
from audit_arm64_function_differences import inspect


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--regions", type=Path, required=True)
    args = parser.parse_args()
    regions = json.loads(args.regions.read_text())["candidate"]
    original = args.candidate.read_bytes()
    with args.candidate.open("rb") as stream:
        elf = ELFFile(stream)
        data = elf.get_section_by_name(".rodata")
        rela = elf.get_section_by_name(".rela.rodata")
        assert data is not None and rela is not None
        start = regions[0]["offset"]
        rel_index, = [i for i, r in enumerate(rela.iter_relocations()) if r["r_offset"] == start]
        byte_offset = data["sh_offset"] + start + 0x30
        addend_offset = rela["sh_offset"] + rel_index * rela["sh_entsize"] + 16
    def ioctl(path):
        result = inspect(path, merge_constants=True, rodata_cstrings=True, regions=regions)
        entry, = result["fastrpc_device_ioctl"]
        assert entry["unknown_relocations"] == 0
        return entry["normalized"]

    baseline = ioctl(args.candidate)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "mutated.ko"
        changed = bytearray(original)
        changed[byte_offset] ^= 1
        path.write_bytes(changed)
        assert ioctl(path) != baseline, "Changed constant bytes were missed"
        changed = bytearray(original)
        addend, = struct.unpack_from("<q", changed, addend_offset)
        struct.pack_into("<q", changed, addend_offset, addend + 1)
        path.write_bytes(changed)
        assert ioctl(path) != baseline, "Changed relocation target was missed"
    print(json.dumps({"constant_byte_mutation": "detected", "relocation_mutation": "detected"}))


if __name__ == "__main__":
    main()
