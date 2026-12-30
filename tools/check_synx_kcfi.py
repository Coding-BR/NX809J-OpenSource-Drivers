#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare KCFI prefixes for exported SYNX functions."""
import argparse
import json
import subprocess
from elftools.elf.elffile import ELFFile
from check_zte_misc_kcfi import prefixes

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--stock", required=True)
p.add_argument("--candidate", required=True)
a = p.parse_args()
lines = subprocess.check_output(["modprobe", "--show-exports", a.stock], text=True).splitlines()
names = [line.split()[1] for line in lines]
with open(a.stock, "rb") as stream:
    table = ELFFile(stream).get_section_by_name(".symtab")
    functions = []
    for name in names:
        syms = table.get_symbol_by_name(name) or []
        if len(syms) != 1:
            raise SystemExit("Missing or ambiguous export: " + name)
        if syms[0]["st_info"]["type"] == "STT_FUNC":
            functions.append(name)
old, new = prefixes(a.stock, functions), prefixes(a.candidate, functions)
result = {"scope": "ARM64 exported function KCFI prefixes only",
          "function_exports": len(functions),
          "matching": sum(old[n] == new[n] for n in functions),
          "symbols": {n: {"stock": old[n], "candidate": new[n]} for n in functions}}
print(json.dumps(result, indent=2))
if result["matching"] != len(functions):
    raise SystemExit(1)
