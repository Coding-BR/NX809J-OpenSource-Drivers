#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare raw function bodies and export names in an IPA diagnostic object."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
from elftools.elf.elffile import ELFFile


def inspect(path):
    functions, exports, sections = defaultdict(Counter), set(), {}
    with Path(path).open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        for symbol in elf.get_section_by_name(".symtab").iter_symbols():
            name, index, size = symbol.name, symbol["st_shndx"], symbol["st_size"]
            if not isinstance(index, int):
                continue
            for prefix in ("__ksymtab_", "__export_symbol_"):
                if name.startswith(prefix):
                    exports.add(name[len(prefix):])
            if symbol["st_info"]["type"] != "STT_FUNC" or not size:
                continue
            if index not in sections:
                sections[index] = elf.get_section(index).data()
            start = symbol["st_value"]
            raw = sections[index][start:start + size]
            functions[name][(size, hashlib.sha256(raw).hexdigest())] += 1
    return functions, exports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True)
    parser.add_argument("--candidate", required=True)
    args = parser.parse_args()
    a, ae = inspect(args.stock)
    b, be = inspect(args.candidate)
    common = a.keys() & b.keys()
    report = {
        "stock_sha256": hashlib.sha256(Path(args.stock).read_bytes()).hexdigest(),
        "candidate_object_sha256": hashlib.sha256(Path(args.candidate).read_bytes()).hexdigest(),
        "stock_function_names": len(a), "candidate_function_names": len(b),
        "common_function_names": len(common),
        "matching_raw_function_names": sum(a[n] == b[n] for n in common),
        "matching_size_function_names": sum(
            sorted(size for (size, _), count in a[n].items() for _ in range(count)) ==
            sorted(size for (size, _), count in b[n].items() for _ in range(count))
            for n in common),
        "stock_only_function_names": sorted(a.keys() - b.keys()),
        "candidate_only_function_names": sorted(b.keys() - a.keys()),
        "stock_export_names": len(ae), "candidate_export_names": len(be),
        "matching_export_names": len(ae & be),
        "stock_only_exports": sorted(ae - be), "candidate_only_exports": sorted(be - ae),
        "scope": "Raw bytes before relocation; export names only. CRCs and behavior unverified.",
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
