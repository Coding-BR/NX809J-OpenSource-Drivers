#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Prepare diagnostic symbol ownership for the local pm_debug build."""
import argparse
import hashlib
from pathlib import Path
import subprocess


def table(option, path):
    output = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc.lower() for crc, name in (line.split() for line in output.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "symbols", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    p.add_argument("--smem", type=Path, help="Optional local SMEM provider for independent CRC verification")
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != (
            "2620130a995694eeeeab1cb91fe21e7f9c5c54ed38941346bcf6ee04676232a6"):
        raise SystemExit("Unexpected stock module")
    imports = table("--show-modversions", a.stock)
    deps = subprocess.check_output(["modinfo", "-F", "depends", str(a.stock)], text=True).strip().split(",")
    if "smem" not in deps or "qcom_smem_get" not in imports:
        raise SystemExit("Expected SMEM dependency absent")
    if a.smem:
        provider = table("--show-exports", a.smem)
        if a.smem.stem != "smem" or provider.get("qcom_smem_get") != imports["qcom_smem_get"]:
            raise SystemExit("SMEM provider CRC differs")
    own = table("--show-exports", a.stock)
    rows, seen = [], set()
    for line in a.symbols.read_text().splitlines():
        fields = line.split()
        if len(fields) < 4:
            continue
        crc, name = fields[:2]
        if name in own or name not in imports:
            continue
        if name in seen or crc.lower() != imports[name]:
            raise SystemExit("Diagnostic CRC mismatch: " + name)
        seen.add(name)
        fields[2] = "smem" if name == "qcom_smem_get" else "vmlinux"
        rows.append("\t".join(fields) + "\t\n")
    if seen != imports.keys():
        raise SystemExit("Missing diagnostic imports: " + ", ".join(sorted(imports.keys() - seen)))
    a.output.write_text("".join(rows))


if __name__ == "__main__":
    main()
