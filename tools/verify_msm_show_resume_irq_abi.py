#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the local kernel type probe against observed stock offsets."""
import argparse
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile

EXPECTED = {
    "task_pid": 0x708, "task_real_cred": 0x8f8, "task_cgroups": 0xb38,
    "cred_uid": 8, "css_dfl": 0x50, "freezer_id": 5, "css_size": 0xd8,
    "cgroup_freeze": 0x770, "binder_task": 0x48, "binder_space": 0x228,
    "binder_flags": 0x14,
}


def symbols(path):
    return {parts[1]: parts[0] for line in path.read_text().splitlines()
            if len(parts := line.split()) >= 2}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("object", "probe-symvers", "input-symvers"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    with a.object.open("rb") as f:
        elf = ELFFile(f)
        table = elf.get_section_by_name(".symtab")
        offsets = {}
        for key in EXPECTED:
            sym, = table.get_symbol_by_name("nx_offset_" + key)
            section = elf.get_section(sym["st_shndx"])
            offsets[key] = struct.unpack_from("<Q", section.data(), sym["st_value"])[0]
    probe, original = symbols(a.probe_symvers), symbols(a.input_symvers)
    if offsets != EXPECTED:
        raise SystemExit(f"Layout differs: {offsets}")
    if probe["system_wq"] != original["system_wq"]:
        raise SystemExit("Control CRC differs")
    if "tracepoint_srcu" in original and original["tracepoint_srcu"] != probe["tracepoint_srcu"]:
        raise SystemExit("Provided tracepoint_srcu CRC differs from probe")
    print(json.dumps({"offsets": {k: hex(v) for k, v in offsets.items()},
                      "control_system_wq": probe["system_wq"],
                      "tracepoint_srcu": probe["tracepoint_srcu"],
                      "tracepoint_srcu_origin": "provided" if "tracepoint_srcu" in original
                      else "local_type_probe_inferred"}, indent=2))


if __name__ == "__main__":
    main()
