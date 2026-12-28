#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check that the ICNSS2 normalizer rejects changes to code, references and flags."""
import argparse
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

from elftools.elf.elffile import ELFFile

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--stock", type=Path, required=True)
p.add_argument("--candidate", type=Path, required=True)
args = p.parse_args()
original = args.candidate.read_bytes()
with args.candidate.open("rb") as stream:
    elf = ELFFile(stream)
    symbols = elf.get_section_by_name(".symtab")
    symbol, = symbols.get_symbol_by_name("icnss_driver_event_post")
    text = elf.get_section(symbol["st_shndx"])
    text_offset = text["sh_offset"] + symbol["st_value"] + 16
    bug = elf.get_section_by_name("__bug_table")["sh_offset"]
    rels = elf.get_section_by_name(".rela.rodata")
    table = elf.get_section(rels["sh_link"])
    string_idx = elf.get_section_index(".rodata.str1.1")
    for i, rel in enumerate(rels.iter_relocations()):
        sym = table.get_symbol(rel["r_info_sym"])
        if sym["st_shndx"] == string_idx:
            addend_offset = rels["sh_offset"] + i * rels["sh_entsize"] + 16
            addend = rel["r_addend"]
            break
    else:
        raise AssertionError("No string relocation found")

cases = ("code", "reference", "bug_flags", "bug_line")
results = {}
with tempfile.TemporaryDirectory(prefix="icnss2-normalizer-test-") as tmp:
    for case in cases:
        data = bytearray(original)
        if case == "code":
            data[text_offset] ^= 1
        elif case == "reference":
            struct.pack_into("<q", data, addend_offset, addend + 1)
        elif case == "bug_flags":
            data[bug + 10] ^= 1
        else:
            line = struct.unpack_from("<H", data, bug + 8)[0]
            struct.pack_into("<H", data, bug + 8, line + 1)
        path = Path(tmp) / (case + ".ko")
        path.write_bytes(data)
        proc = subprocess.run([sys.executable, str(Path(__file__).with_name("compare_icnss2_runtime.py")),
                               "--stock", str(args.stock), "--candidate", str(path)],
                              capture_output=True, text=True)
        result = json.loads(proc.stdout)
        expected = case == "bug_line"
        assert result["match"] == expected and (proc.returncode == 0) == expected, (case, proc.stderr)
        if expected:
            assert len(result["bug_line_differences"]) >= 1
        results[case] = "accepted_with_reported_line" if expected else "rejected"
print(json.dumps(results, indent=2))
