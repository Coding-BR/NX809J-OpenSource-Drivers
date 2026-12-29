#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Annotate diagnostic QCACLD symbol ownership from read-only live kallsyms."""
import argparse
from collections import Counter, defaultdict
from hashlib import file_digest
import json
from pathlib import Path
import subprocess


def run(*args):
    return subprocess.check_output(args, text=True, timeout=45)


def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--symvers", required=True, type=Path)
    p.add_argument("--output-symvers", required=True, type=Path)
    a = p.parse_args()
    versions = {name: crc.lower() for crc, name in
                (line.split() for line in run("modprobe", "--show-modversions", str(a.stock)).splitlines())}
    deps = run("modinfo", "-F", "depends", str(a.stock)).strip().split(",")
    dep_names = {name.replace("-", "_"): name for name in deps if name}
    rows = [line.split("\t") for line in a.symvers.read_text().splitlines()]
    table = {}
    for fields in rows:
        if len(fields) >= 3 and fields[1] in versions:
            if fields[1] in table:
                raise ValueError("Duplicate symvers symbol " + fields[1])
            table[fields[1]] = fields
    if set(table) != set(versions):
        raise ValueError("Diagnostic table lacks stock imports")
    for name, crc in versions.items():
        if table[name][0].lower() != crc:
            raise ValueError("Diagnostic CRC differs from stock for " + name)

    # Discard addresses immediately. Only imported names and owner labels are retained.
    owners = defaultdict(set)
    proc = subprocess.Popen([a.adb, "exec-out", "su", "-c", "cat /proc/kallsyms"],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    for line in proc.stdout:
        fields = line.split()
        if len(fields) >= 3 and fields[2] in versions:
            owner = fields[3].strip("[]") if len(fields) > 3 else "vmlinux"
            owners[fields[2]].add(owner)
    stderr = proc.stderr.read()
    if proc.wait(timeout=45):
        raise RuntimeError("Cannot read device symbols: " + stderr)
    records = {}
    for name in sorted(versions):
        if len(owners[name]) != 1:
            raise ValueError("Missing or ambiguous live owner for " + name)
        observed = next(iter(owners[name]))
        if observed != "vmlinux" and observed not in dep_names:
            raise ValueError("Unexpected live provider for " + name + ": " + observed)
        provider = dep_names.get(observed, observed)
        table[name][2] = provider
        records[name] = {"crc": versions[name], "provider": provider}
    counts = Counter(r["provider"] for r in records.values())
    if set(dep_names.values()) - set(counts):
        raise ValueError("Live ownership does not cover all stock dependencies")
    a.output_symvers.write_text("\n".join("\t".join(row) for row in rows) + "\n")
    print(json.dumps({"scope": "Read-only live kallsyms owner labels for stock imports, with CRCs checked against the diagnostic table. Ownership is observed, not an independent export ABI proof.",
                      "stock_sha256": digest(a.stock), "input_symvers_sha256": digest(a.symvers),
                      "output_symvers_sha256": digest(a.output_symvers),
                      "live_kernel_release": run(a.adb, "shell", "uname", "-r").strip(),
                      "stock_dependencies": deps, "provider_counts": dict(sorted(counts.items())),
                      "symbols": records}, indent=2))


if __name__ == "__main__":
    main()
