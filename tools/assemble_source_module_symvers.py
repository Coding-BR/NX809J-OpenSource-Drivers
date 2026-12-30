#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Collect imports from source-built kernel and provider modules."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from elftools.elf.elffile import ELFFile
from compare_export_classes import inspect as export_classes


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    lines = subprocess.check_output(["modprobe", option, str(path)], text=True).splitlines()
    return {name: crc.lower() for crc, name in (line.split() for line in lines)}


def module_exports(path):
    crcs = versions(path, "--show-exports")
    classes = export_classes(path)
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        namespaces = {}
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            idx = sym["st_shndx"]
            if sym.name.startswith("__kstrtabns_") and isinstance(idx, int):
                data = elf.get_section(idx).data()
                namespaces[sym.name.removeprefix("__kstrtabns_")] = data[sym["st_value"]:].split(b"\0", 1)[0].decode()
    for name, crc in crcs.items():
        if name not in classes or name not in namespaces:
            raise ValueError("Missing export class or namespace: " + name)
        kind = {"__ksymtab": "EXPORT_SYMBOL", "__ksymtab_gpl": "EXPORT_SYMBOL_GPL"}[classes[name]]
        yield name, crc, kind, namespaces[name]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("stock", "candidate", "kernel-symvers", "output", "evidence"):
        p.add_argument("--" + arg, type=Path, required=True)
    p.add_argument("--provider", action="append", default=[], metavar="OWNER=PATH")
    a = p.parse_args()
    expected = versions(a.stock, "--show-modversions")
    lines = subprocess.check_output(["llvm-nm", "-u", str(a.candidate)], text=True).splitlines()
    required = {line.split()[-1] for line in lines if line.split()} - {"__this_module"}
    required.add("module_layout")
    rows, evidence = {}, {}

    def add(name, crc, owner, kind, namespace):
        if name not in required:
            return
        if name in rows or expected.get(name) != crc:
            raise SystemExit("Duplicate or mismatched source CRC: " + name)
        rows[name] = (crc, name, owner, kind, namespace)
        evidence[owner]["imports"].append(name)

    evidence["vmlinux"] = {"sha256": digest(a.kernel_symvers), "imports": []}
    for line in a.kernel_symvers.read_text().splitlines():
        crc, name, _, kind, namespace = line.split("\t")
        add(name, crc.lower(), "vmlinux", kind, namespace)
    for item in a.provider:
        owner, path = item.split("=", 1)
        path = Path(path)
        if owner in evidence:
            raise SystemExit("Duplicate provider: " + owner)
        evidence[owner] = {"sha256": digest(path), "imports": []}
        for name, crc, kind, namespace in module_exports(path):
            add(name, crc, owner, kind, namespace)
    if set(rows) != required:
        raise SystemExit("Missing source exports: " + ", ".join(sorted(required - set(rows))))
    a.output.write_text("".join("\t".join(rows[n]) + "\n" for n in sorted(rows)))
    a.evidence.write_text(json.dumps({"scope": "Source-derived exports. Provider functionality remains unverified.",
                                      "providers": evidence}, indent=2, sort_keys=True) + "\n")
    print("Source-backed versions:", len(rows))


if __name__ == "__main__":
    main()
