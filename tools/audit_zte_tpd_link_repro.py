#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare source-linked touchscreen builds and their previous diagnostic reference."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from elftools.elf.elffile import ELFFile


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    result = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {n: c for c, n in (line.split() for line in result.splitlines())}


def allocated(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected ARM64 ELF")
        content, relocations = {}, {}
        for section in elf.iter_sections():
            if section["sh_flags"] & 2 and section.name != ".note.gnu.build-id":
                content[section.name] = (section["sh_type"], section["sh_size"],
                                         hashlib.sha256(section.data()).hexdigest())
        for section in elf.iter_sections():
            if section["sh_type"] != "SHT_RELA":
                continue
            target = elf.get_section(section["sh_info"])
            if not target["sh_flags"] & 2:
                continue
            symbols = elf.get_section(section["sh_link"])
            entries = []
            for rel in section.iter_relocations():
                symbol = symbols.get_symbol(rel["r_info_sym"])
                index = symbol["st_shndx"]
                if symbol["st_info"]["type"] == "STT_SECTION" and isinstance(index, int):
                    name = "section:" + elf.get_section(index).name
                    value = symbol["st_value"]
                else:
                    name, value = symbol.name, 0
                entries.append((rel["r_offset"], rel["r_info_type"], name, value, rel["r_addend"]))
            relocations[section.name] = sorted(entries)
        return content, relocations


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("first", "second", "reference", "stock", "functions", "table-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    table = json.loads(a.table_report.read_text())
    functions = json.loads(a.functions.read_text())
    first, previous = allocated(a.first), allocated(a.reference)
    checks = {
        "reproducible_full_elf": sha(a.first) == sha(a.second),
        "allocated_sections_match_reference": first[0] == previous[0],
        "allocated_relocations_match_reference": first[1] == previous[1],
        "imports_match_reference": versions(a.first, "--show-modversions") == versions(a.reference, "--show-modversions"),
        "exports_match_stock": versions(a.first, "--show-exports") == versions(a.stock, "--show-exports"),
        "reference_hash_matches_audit": sha(a.reference) == table["candidate_reference_sha256"],
    }
    report = {"first_sha256": sha(a.first), "second_sha256": sha(a.second),
              "reference_sha256": sha(a.reference), "stock_sha256": sha(a.stock),
              "table": table, "checks": checks, "hardware_tested": False,
              "normalized_function_names": {k: functions[k] for k in (
                  "stock_names", "candidate_names", "matching_normalized_names", "match")},
              "scope": "Allocated sections and relocations compared with the prior diagnostic build. "
                       "Build ID and debug metadata excluded from that comparison. No physical test."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(checks, sort_keys=True))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
