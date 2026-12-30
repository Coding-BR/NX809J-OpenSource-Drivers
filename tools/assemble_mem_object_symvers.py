#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Assemble mem_object imports from source-generated kernel and module exports."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from assemble_msm_performance_symvers import export_rows
from elftools.elf.elffile import ELFFile
from compare_export_classes import inspect as export_classes


def run(*args):
    return subprocess.check_output(args, text=True)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    return {n: c.lower() for c, n in
            (line.split() for line in run("modprobe", option, str(path)).splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "kernel-build", "kernel-symvers", "si-core", "si-async",
                 "scm", "mem-buf", "output", "evidence"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    expected = versions(a.stock, "--show-modversions")
    required = {line.split()[-1] for line in run("llvm-nm", "-u", str(a.candidate)).splitlines() if line.split()}
    required.discard("__this_module")
    required.add("module_layout")
    rows, evidence = {}, {}

    def add(name, crc, owner, kind, namespace):
        if name not in required:
            return
        if name in rows or expected.get(name) != crc:
            raise SystemExit("Duplicate or mismatched source CRC: " + name)
        rows[name] = (crc, name, owner, kind, namespace)
        evidence[owner]["imports"].append(name)

    evidence["vmlinux"] = {"symvers_sha256": digest(a.kernel_symvers), "imports": []}
    for line in a.kernel_symvers.read_text().splitlines():
        crc, name, _, kind, namespace = line.split("\t")
        add(name, crc.lower(), "vmlinux", kind, namespace)
    evidence["si_core_module"] = {"object_sha256": [digest(a.si_core), digest(a.si_async)], "imports": []}
    for path in (a.si_core, a.si_async):
        for name, (crc, kind, namespace) in export_rows(path, a.kernel_build).items():
            add(name, crc, "si_core_module", kind, namespace)
    for owner, path in (("qcom-scm", a.scm), ("mem_buf_dev", a.mem_buf)):
        exports = versions(path, "--show-exports")
        evidence[owner] = {"module_sha256": digest(path), "imports": []}
        classes = export_classes(path)
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            table = elf.get_section_by_name(".symtab")
            namespaces = {}
            for sym in table.iter_symbols():
                idx = sym["st_shndx"]
                if sym.name.startswith("__kstrtabns_") and isinstance(idx, int):
                    data = elf.get_section(idx).data()
                    namespaces[sym.name.removeprefix("__kstrtabns_")] = data[sym["st_value"]:].split(b"\0", 1)[0].decode()
        for name, crc in exports.items():
            if name not in required:
                continue
            if name not in classes or name not in namespaces:
                raise SystemExit("Missing export class or namespace: " + name)
            kind = {"__ksymtab": "EXPORT_SYMBOL", "__ksymtab_gpl": "EXPORT_SYMBOL_GPL"}[classes[name]]
            add(name, crc, owner, kind, namespaces[name])
    if set(rows) != required:
        raise SystemExit("Missing source exports: " + ", ".join(sorted(required - set(rows))))
    a.output.write_text("".join("\t".join(rows[n]) + "\n" for n in sorted(rows)))
    a.evidence.write_text(json.dumps({"scope": "Source-derived exports. Provider functionality remains unverified.",
                                      "providers": evidence}, indent=2, sort_keys=True) + "\n")
    print("Source-backed versions:", len(rows))


if __name__ == "__main__":
    main()
