#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare WLAN module symbols and CRCs. This is a static baseline only."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import subprocess

from elftools.elf.elffile import ELFFile
from compare_module_versions import compare, versions


def inspect(path):
    result = defaultdict(list)
    with path.open("rb") as f:
        elf = ELFFile(f)
        assert elf["e_machine"] == "EM_AARCH64" and elf.little_endian
        sections = list(elf.iter_sections())
        data = {}
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            idx, size, start = sym["st_shndx"], sym["st_size"], sym["st_value"]
            if (sym["st_info"]["type"] != "STT_FUNC" or not isinstance(idx, int)
                    or not size or not sections[idx]["sh_flags"] & 4 or not sym.name):
                continue
            if idx not in data:
                data[idx] = sections[idx].data()
            body = data[idx][start:start + size]
            assert len(body) == size
            result[sym.name].append((size, hashlib.sha256(body).hexdigest()))
    return result


def metadata(path):
    return {key: subprocess.check_output(["modinfo", "-F", key, str(path)], text=True).strip().splitlines()
            for key in ("name", "license", "depends", "alias", "vermagic")}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path)
    p.add_argument("--details", action="store_true")
    p.add_argument("--names-output", type=Path, help="Write the differing function names as JSON")
    a = p.parse_args()
    stock = inspect(a.stock)
    sha = lambda x: hashlib.sha256(x.read_bytes()).hexdigest()
    report = {"scope": "static names, raw function bytes and module CRCs; relocations and behavior not compared",
              "stock_sha256": sha(a.stock), "stock_function_entries": sum(map(len, stock.values())),
              "stock_unique_function_names": len(stock), "hardware_tested": False}
    if a.candidate:
        cand = inspect(a.candidate)
        shared = stock.keys() & cand.keys()
        raw = sum(sum((Counter(stock[n]) & Counter(cand[n])).values()) for n in shared)
        report.update(candidate_sha256=sha(a.candidate), candidate_function_entries=sum(map(len, cand.values())),
                      candidate_unique_function_names=len(cand), shared_function_names=len(shared),
                      raw_identical_function_entries=raw, stock_only_names=len(stock.keys()-cand.keys()),
                      candidate_only_names=len(cand.keys()-stock.keys()))
        if a.names_output:
            names = {"stock_only": sorted(stock.keys()-cand.keys()),
                     "candidate_only": sorted(cand.keys()-stock.keys())}
            a.names_output.write_text(json.dumps(names, indent=2) + "\n")
        if a.details:
            report["stock_only"] = sorted(stock.keys()-cand.keys())
            report["candidate_only"] = sorted(cand.keys()-stock.keys())
        for key, opt in (("imports", "--show-modversions"), ("exports", "--show-exports")):
            row = compare(versions(a.stock, opt), versions(a.candidate, opt))
            if a.details:
                report[key] = row
            else:
                report[key] = {k: len(v) if isinstance(v, (list, dict)) else v for k, v in row.items()}
        ma, mb = metadata(a.stock), metadata(a.candidate)
        if ma["depends"] and mb["depends"]:
            ma["depends"] = sorted(ma["depends"][0].split(","))
            mb["depends"] = sorted(mb["depends"][0].split(","))
        report["metadata_matches"] = {k: sorted(ma[k]) == sorted(mb[k]) for k in ma}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
