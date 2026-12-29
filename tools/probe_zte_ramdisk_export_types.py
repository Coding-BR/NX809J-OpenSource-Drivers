#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Test a bounded set of source-level signatures with the configured Kbuild."""
import argparse
import itertools
import json
from pathlib import Path
import re
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kernel-source", type=Path, required=True)
    parser.add_argument("--kernel-out", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    types = ["unsigned char *", "char *", "signed char *", "const unsigned char *",
             "const char *", "void *", "const void *", "u8 *", "const u8 *",
             "s8 *", "u32 *", "int *"]
    lengths = ["int", "unsigned int", "long", "unsigned long", "short",
               "unsigned short", "char", "unsigned char", "signed char", "u8",
               "u16", "u32", "size_t", "ssize_t", "bool"]
    returns = ["int", "long", "unsigned int", "unsigned long", "short",
               "unsigned short", "ssize_t", "void"]
    cases = list(itertools.product(returns, types, lengths))
    with tempfile.TemporaryDirectory(prefix="nx809j-type-probe-") as temp:
        path = Path(temp)
        (path / "Makefile").write_text("obj-m += type_matrix.o\n")
        source = ["#include <linux/module.h>"]
        for i, (result, pointer, length) in enumerate(cases):
            body = "return;" if result == "void" else "return 0;"
            source.extend([f"{result} probe_{i}({pointer} val, {length} len) {{ {body} }}",
                           f"EXPORT_SYMBOL(probe_{i});"])
        (path / "type_matrix.c").write_text("\n".join(source) + "\n")
        subprocess.run(["make", "-s", "-C", str(args.kernel_source.resolve()),
                        "O=" + str(args.kernel_out.resolve()), "ARCH=arm64", "LLVM=1",
                        "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
                        "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=",
                        "M=" + str(path), "type_matrix.o"], check=True)
        command = (path / ".type_matrix.o.cmd").read_text()
        crcs = dict(re.findall(r"^#SYMVER probe_(\d+) (0x[0-9a-f]+)$", command, re.M))
        if len(crcs) != len(cases):
            raise SystemExit("Incomplete Kbuild export CRC output")
        report = {"scope": "Bounded primitive type combinations only. No device test.",
                  "stock_export_crc": "0x202c6005", "cases": len(cases),
                  "control_crc": crcs[str(cases.index(("int", "unsigned char *", "int")))],
                  "matches": [list(cases[int(i)]) for i, crc in crcs.items()
                              if crc == "0x202c6005"]}
        args.output.write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report))


if __name__ == "__main__":
    main()
