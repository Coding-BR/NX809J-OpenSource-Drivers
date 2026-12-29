#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check original WLAN imports against the supplied diagnostic symbol table."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from compare_module_versions import versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--symvers", required=True, type=Path)
    a = p.parse_args()
    imports = versions(a.stock, "--show-modversions")
    table = {}
    for line in a.symvers.read_text().splitlines():
        fields = line.split("\t")
        if len(fields) >= 3:
            assert fields[1] not in table
            table[fields[1]] = (fields[0].lower(), fields[2])
    missing = sorted(imports.keys() - table.keys())
    different = sorted(n for n in imports.keys() & table.keys() if imports[n] != table[n][0])
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    report = {"stock_sha256": sha(a.stock), "symvers_sha256": sha(a.symvers),
              "stock_imports": len(imports), "matching_crcs": len(imports) - len(missing) - len(different),
              "missing": missing, "crc_differences": different,
              "provider_symbol_counts": dict(sorted(Counter(table[n][1] for n in imports.keys() & table.keys()).items())),
              "scope": "Diagnostic CRC comparison; vmlinux ownership follows the supplied table. No runtime verification."}
    print(json.dumps(report, indent=2))
    if missing or different:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
