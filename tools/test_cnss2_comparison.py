#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check that the CNSS2 comparator rejects code and MHI data changes."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from elftools.elf.elffile import ELFFile


def mutate(source, output, symbol, kind):
    data = bytearray(source.read_bytes())
    with source.open("rb") as stream:
        elf = ELFFile(stream)
        syms = elf.get_section_by_name(".symtab").get_symbol_by_name(symbol)
        if not syms or len(syms) != 1:
            raise ValueError("Expected one symbol: " + symbol)
        sym = syms[0]
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        section = elf.get_section(idx)
        excluded = set()
        for sec in elf.iter_sections():
            if sec["sh_type"] == "SHT_RELA" and sec["sh_info"] == idx:
                for rel in sec.iter_relocations():
                    excluded.update(range(rel["r_offset"], rel["r_offset"] + 8))
        if kind == "code":
            pos = start + 4
            assert not any(p in excluded for p in range(pos, pos + 4))
        else:
            pos = next(p for p in range(start, start + size)
                       if p not in excluded and data[section["sh_offset"] + p])
        data[section["sh_offset"] + pos] ^= 1
    output.write_bytes(data)


def compare(stock, candidate):
    script = Path(__file__).with_name("compare_cnss2_runtime.py")
    proc = subprocess.run([sys.executable, str(script), "--stock", str(stock),
                           "--candidate", str(candidate), "--report-only"],
                          check=True, text=True, capture_output=True)
    return json.loads(proc.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    result = {"baseline_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest()}
    baseline = compare(args.candidate, args.candidate)
    assert baseline["match"]
    result["baseline_match"] = True
    with tempfile.TemporaryDirectory() as tmp:
        for kind, symbol, check in (("code", "cnss_get_bus_type", "normalized_function_bodies"),
                                    ("mhi_data", "cnss_mhi_channels", "objects:.rodata")):
            path = Path(tmp) / (kind + ".ko")
            mutate(args.candidate, path, symbol, kind)
            report = compare(args.candidate, path)
            assert not report["match"] and not report["checks"][check], kind
            result[kind] = {"symbol": symbol, "rejected": True, "failed_check": check}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
