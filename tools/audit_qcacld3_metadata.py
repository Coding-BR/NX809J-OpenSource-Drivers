#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare QCACLD module metadata and import CRCs without loading a module."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import subprocess


def command(*args):
    return subprocess.check_output(args, text=True).strip()


def inspect(path):
    with path.open("rb") as f:
        digest = file_digest(f, "sha256").hexdigest()
    fields = {key: command("modinfo", "-F", key, str(path))
              for key in ("name", "license", "vermagic", "depends", "signer", "alias")}
    fields["depends"] = sorted(filter(None, fields["depends"].split(",")))
    fields["alias"] = sorted(fields["alias"].splitlines())
    versions = {}
    for line in command("modprobe", "--show-modversions", str(path)).splitlines():
        crc, symbol = line.split()
        if symbol in versions:
            raise ValueError("Duplicate import " + symbol)
        versions[symbol] = crc.lower()
    return digest, fields, versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--candidate", required=True, type=Path)
    a = p.parse_args()
    sh, sm, sv = inspect(a.stock)
    ch, cm, cv = inspect(a.candidate)
    differences = {n: {"stock": sv.get(n), "candidate": cv.get(n)}
                   for n in sorted(sv.keys() | cv.keys()) if sv.get(n) != cv.get(n)}
    print(json.dumps({"scope": "ELF metadata and import CRCs only. No signature, load or runtime validation is implied.",
                      "stock_sha256": sh, "candidate_sha256": ch,
                      "stock": sm, "candidate": cm,
                      "metadata_matches": {k: sm[k] == cm[k] for k in sm},
                      "stock_imports": len(sv), "candidate_imports": len(cv),
                      "import_differences": differences}, indent=2))


if __name__ == "__main__":
    main()
