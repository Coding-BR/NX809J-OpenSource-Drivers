#!/usr/bin/env python3
"""Compare every ELF function symbol, including repeated local names."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from elftools.elf.elffile import ELFFile

def inspect(path):
    result = Counter()
    with open(path, "rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        sections = {}
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            idx, size = sym["st_shndx"], sym["st_size"]
            if sym["st_info"]["type"] != "STT_FUNC" or not isinstance(idx, int) or not size:
                continue
            if idx not in sections:
                sections[idx] = elf.get_section(idx).data()
            start = sym["st_value"]
            data = sections[idx][start:start + size]
            if len(data) != size:
                raise ValueError("Function outside its section: " + sym.name)
            result[(sym.name, size, hashlib.sha256(data).hexdigest())] += 1
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True)
    p.add_argument("--candidate", required=True)
    args = p.parse_args()
    a, b = inspect(args.stock), inspect(args.candidate)
    names = defaultdict(list)
    for (name, size, digest), count in a.items():
        names[name].extend([{"size": size, "sha256": digest}] * count)
    def describe(counter):
        return [{"name": name, "size": size, "sha256": digest, "count": n}
                for (name, size, digest), n in sorted(counter.items())]
    report = {"match": a == b, "stock_symbols": sum(a.values()),
              "candidate_symbols": sum(b.values()), "matching_symbols": sum((a & b).values()),
              "duplicate_stock_names": {k: v for k, v in names.items() if len(v) > 1},
              "stock_only": describe(a - b), "candidate_only": describe(b - a)}
    print(json.dumps(report, indent=2, sort_keys=True))
    if a != b:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
