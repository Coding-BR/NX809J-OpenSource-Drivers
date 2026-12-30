#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Assemble offline MSM performance imports from source-generated exports."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(*args):
    return subprocess.check_output(args, text=True)


def export_rows(path, build):
    path = path.resolve()
    with tempfile.TemporaryDirectory(prefix="nx809j-perf-exports-") as temp:
        d = Path(temp)
        (d / "vmlinux.o").symlink_to(path)
        (d / ".vmlinux.objs").write_text(str(path) + "\n")
        subprocess.run([str(build / "scripts/mod/modpost"), "-M", "-m", "-o",
                        "Module.symvers", "vmlinux.o"], cwd=d, check=True)
        return {name: (crc.lower(), kind, namespace)
                for crc, name, _, kind, namespace in
                (line.split("\t") for line in (d / "Module.symvers").read_text().splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "kernel-build", "kernel-symvers", "core-ctl", "pmu", "output", "evidence"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    expected = {n: c.lower() for c, n in (line.split() for line in
                run("modprobe", "--show-modversions", str(a.stock)).splitlines())}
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
    for owner, path in (("sched-walt", a.core_ctl), ("qcom-pmu-lib", a.pmu)):
        evidence[owner] = {"object_sha256": digest(path), "imports": []}
        for name, (crc, kind, namespace) in export_rows(path, a.kernel_build).items():
            add(name, crc, owner, kind, namespace)
    if set(rows) != required:
        raise SystemExit("Missing source exports: " + ", ".join(sorted(required - set(rows))))
    a.output.write_text("".join("\t".join(rows[n]) + "\n" for n in sorted(rows)))
    a.evidence.write_text(json.dumps({"scope": "Source object exports and kernel CRCs only. Provider modules remain unverified.",
                                      "providers": evidence}, indent=2, sort_keys=True) + "\n")
    print("Source-backed versions:", len(rows))


if __name__ == "__main__":
    main()
