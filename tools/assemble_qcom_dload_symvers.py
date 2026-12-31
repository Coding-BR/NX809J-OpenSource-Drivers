#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Assemble direct QCOM download-mode CRCs from source-built providers."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from assemble_source_module_symvers import module_exports, versions

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "kernel-symvers", "local-symvers", "scm-module",
                 "minidump-module", "output", "evidence"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    plan = json.loads((ROOT / "references/nx809j-qcom-dload-mode/sources.json").read_text())
    if sha(a.stock) != plan["stock_sha256"]:
        raise SystemExit("Unexpected stock module")
    for path, report in zip((a.scm_module, a.minidump_module), plan["provider_reports"]):
        if sha(path) != json.loads((ROOT / report).read_text())["candidate_sha256"]:
            raise SystemExit("Unexpected source-built provider: " + str(path))
    expected = versions(a.stock, "--show-modversions")
    names = {line.split()[-1] for line in subprocess.check_output(
        ["llvm-nm", "-u", str(a.candidate)], text=True).splitlines() if line.split()}
    names.discard("__this_module")
    names.add("module_layout")
    if names != set(expected):
        raise SystemExit("Candidate imports differ from stock: " + str(sorted(names ^ set(expected))))
    rows, providers = {}, {}

    def add(name, crc, owner, kind, namespace):
        if name not in names:
            return
        if name in rows or expected[name] != crc.lower():
            raise SystemExit("Duplicate or mismatched CRC: " + name)
        rows[name] = (crc.lower(), name, owner, kind, namespace)
        providers.setdefault(owner, []).append(name)

    for table in (a.kernel_symvers, a.local_symvers):
        for line in table.read_text().splitlines():
            crc, name, owner, kind, namespace = line.split("\t")
            owner = Path(owner).name
            add(name, crc, owner, kind, namespace)
    for owner, path in (("qcom-scm", a.scm_module), ("minidump", a.minidump_module)):
        for name, crc, kind, namespace in module_exports(path):
            add(name, crc, owner, kind, namespace)
    if set(rows) != names:
        raise SystemExit("Missing source exports: " + str(sorted(names - rows.keys())))
    a.output.write_text("".join("\t".join(rows[n]) + "\n" for n in sorted(rows)))
    a.evidence.write_text(json.dumps({
        "scope": "Direct import CRCs from source-built objects and pinned provider modules only. "
                 "Transitive provider behavior is outside this comparison.",
        "providers": {k: sorted(v) for k, v in sorted(providers.items())},
        "provider_module_sha256": {"qcom-scm": sha(a.scm_module), "minidump": sha(a.minidump_module)},
        "import_count": len(rows),
    }, indent=2) + "\n")


if __name__ == "__main__":
    main()
