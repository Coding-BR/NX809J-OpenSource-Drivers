#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare bounded source-level KCFI type hypotheses with the stock module."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

from elftools.elf.elffile import ELFFile
from compare_module_kcfi import inspect


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prototype_tags(clang):
    declarations = [
        "int extract_old(struct zte_ramdisk_reboot_data *a, char *b, char *c, size_t d)",
        "int extract_const_old(struct zte_ramdisk_reboot_data *a, const char *b, char *c, size_t d)",
        "int extract_new(struct zte_ramdisk_reboot *a, char *b, char *c, size_t d)",
        "int extract_const_new(struct zte_ramdisk_reboot *a, const char *b, char *c, size_t d)",
        "int scan_old(struct zte_ramdisk_reboot_data *a, const char **b, size_t c, int *d, char (*e)[128])",
        "int scan_new(struct zte_ramdisk_reboot *a, const char **b, size_t c, int *d, char (*e)[128])",
    ]
    source = ("struct zte_ramdisk_reboot_data; struct zte_ramdisk_reboot;\n"
              "typedef unsigned long size_t;\n" +
              "\n".join("__attribute__((noinline,used)) " + d + " { return 0; }"
                        for d in declarations))
    with tempfile.TemporaryDirectory() as tmp:
        src, obj = Path(tmp) / "types.c", Path(tmp) / "types.o"
        src.write_text(source)
        subprocess.run([clang, "--target=aarch64-linux-gnu", "-O2", "-fsanitize=kcfi",
                        "-fsanitize-cfi-icall-experimental-normalize-integers",
                        "-c", str(src), "-o", str(obj)], check=True)
        tags = inspect(obj)
    if len(tags) != len(declarations):
        raise ValueError("Missing generated KCFI prefixes")
    return [{"declaration": d, "tag": tags[d.split("(")[0].split()[-1]]} for d in declarations]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clang", required=True)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = inspect(args.stock), inspect(args.candidate)
    names = ["extract_ocp_info", "extract_sn_info", "zte_check_xbl_log_lines"]
    if any(name not in stock or name not in candidate for name in names):
        raise ValueError("Missing target KCFI prefix")
    report = {
        "stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
        "compiler": subprocess.check_output([args.clang, "--version"], text=True).splitlines()[0],
        "hypotheses": prototype_tags(args.clang),
        "functions": {name: {"stock": stock[name], "candidate": candidate[name],
                             "match": stock[name] == candidate[name]} for name in names},
        "scope": "Type hashes constrain hypotheses and do not uniquely prove original C declarations."
    }
    args.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
