#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Find narrow ARM64 haptic layout differences in a compiled source probe."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess

from elftools.elf.elffile import ELFFile
from compare_ledtrig_functions import inspect


def functions(path):
    result = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            idx, size = sym["st_shndx"], sym["st_size"]
            if (sym["st_info"]["type"] != "STT_FUNC" or not isinstance(idx, int)
                    or not size or not sym.name.startswith("aw8693x_")):
                continue
            start = sym["st_value"]
            data = elf.get_section(idx).data()[start:start + size]
            result[sym.name] = struct.unpack("<" + "I" * (size // 4), data)
    return result


def layout_field(obj, structure, field):
    layout = subprocess.check_output(["pahole", "-C", structure, str(obj)],
                                     text=True, stderr=subprocess.DEVNULL)
    match = re.search(r"\b" + re.escape(field) + r";\s*/\*\s*(\d+)\s+(\d+)\s*\*/", layout)
    if not match:
        raise ValueError("Cannot locate " + structure + "." + field)
    return int(match.group(1)), int(match.group(2))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "object", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = functions(a.stock), functions(a.candidate)
    si, ci = inspect(a.stock), inspect(a.candidate)
    auto, auto_size = layout_field(a.object, "aw_haptic", "auto_boost")
    ram, _ = layout_field(a.object, "aw_haptic", "ram")
    base, base_size = layout_field(a.object, "aw_haptic_ram", "base_addr")
    fields = [(auto, auto_size, "auto_boost"), (ram + base, base_size, "ram.base_addr")]
    rows = []
    for name in sorted(stock.keys() & candidate.keys()):
        x, y = stock[name], candidate[name]
        if len(x) != len(y) or si[name]["external_branches"] != ci[name]["external_branches"]:
            continue
        differences = []
        for i, (u, v) in enumerate(zip(x, y)):
            if u == v:
                continue
            mask = ~(0xfff << 10) & 0xffffffff
            # Unsigned immediate integer load/store, based on the first argument.
            if ((u & 0x3b000000) != 0x39000000 or (v & 0x3b000000) != 0x39000000
                    or (u & mask) != (v & mask) or ((v >> 5) & 31) != 0):
                break
            scale = (v >> 30) & 3
            differences.append({"instruction_offset": i * 4,
                                "stock_offset": ((u >> 10) & 4095) << scale,
                                "candidate_offset": ((v >> 10) & 4095) << scale,
                                "access_bytes": 1 << scale})
        else:
            if differences:
                for diff in differences:
                    diff["candidate_field_hypotheses"] = [
                        name for offset, size, name in fields
                        if offset <= diff["candidate_offset"] and
                        diff["candidate_offset"] + diff["access_bytes"] <= offset + size]
                rows.append({"function": name, "size": len(x) * 4, "differences": differences})
    result = {"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "candidate_fields": {name: {"offset": off, "size": size} for off, size, name in fields},
              "matches": rows,
              "scope": "Only equal-size functions with identical instructions except x0-based unsigned "
                       "memory offsets and matching external call counts. Field identities in stock "
                       "are hypotheses. Register provenance and data relocations need further review."}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
