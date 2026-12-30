#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Combine only source-generated, stock-compatible SYNX import versions."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def run(*args):
    return subprocess.check_output(args, text=True)


def versions(path, flag):
    return {n: c.lower() for c, n in (line.split() for line in run("modprobe", flag, str(path)).splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("candidate", "stock", "kernel-symvers", "hw-fence", "ipclite", "rproc", "output", "evidence"):
        p.add_argument("--" + arg, type=Path, required=True)
    a = p.parse_args()
    expected = versions(a.stock, "--show-modversions")
    required = {l.split()[-1] for l in run("llvm-nm", "-u", str(a.candidate)).splitlines() if l.split()}
    required.discard("__this_module")
    required.add("module_layout")
    rows, evidence = {}, {}
    for owner, table, module in [
        ("vmlinux", a.kernel_symvers, None),
        ("msm_hw_fence", a.hw_fence.parent / "Module.symvers", a.hw_fence),
        ("ipclite", a.ipclite.parent / "Module.symvers", a.ipclite),
        ("rproc_qcom_common", a.rproc.parent / "Module.symvers", a.rproc),
    ]:
        module_versions = versions(module, "--show-exports") if module else None
        if module:
            actual_name = run("modinfo", "-F", "name", str(module)).strip()
            if actual_name != owner:
                raise SystemExit("Unexpected provider: " + actual_name)
        evidence[owner] = {"symvers_sha256": hashlib.sha256(table.read_bytes()).hexdigest(),
                           "module_sha256": hashlib.sha256(module.read_bytes()).hexdigest() if module else None,
                           "imports": []}
        for line in table.read_text().splitlines():
            crc, name, _, kind, namespace = line.split("\t")
            if name not in required:
                continue
            crc = crc.lower()
            if expected.get(name) != crc or (module_versions is not None and module_versions.get(name) != crc):
                raise SystemExit("Provider CRC mismatch: " + name)
            if name in rows:
                raise SystemExit("Duplicate provider: " + name)
            rows[name] = (crc, name, owner, kind, namespace)
            evidence[owner]["imports"].append(name)
    if required != set(rows):
        raise SystemExit("Missing source providers: " + ", ".join(sorted(required - set(rows))))
    a.output.write_text("".join("\t".join(rows[n]) + "\n" for n in sorted(rows)))
    a.evidence.write_text(json.dumps({"scope": "source-generated dependency tables checked against stock CRCs",
                                      "providers": evidence}, indent=2) + "\n")
    print("Source-backed imports:", len(rows))


if __name__ == "__main__":
    main()
