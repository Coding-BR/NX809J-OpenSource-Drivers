#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile EVA layout constants in an isolated copy of the pinned source."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PORT = ROOT / "variants/nx809j-msm-eva-port"
CONFIG = "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("kernel", "kernel-out", "output"):
        p.add_argument("--" + n, type=Path, required=True)
    a = p.parse_args()
    kernel, build, out = (x.resolve() for x in (a.kernel, a.kernel_out, a.output))
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output directory without spaces or parentheses")
    if sha(build / ".config") != CONFIG:
        raise SystemExit("Device configuration differs")
    plan = json.loads((PORT / "sources.json").read_text())
    for name, entry in plan["files"].items():
        if sha(PORT / name) != entry["local_sha256"]:
            raise SystemExit("Source changed: " + name)
    if sha(PORT / "Kbuild") != plan["kbuild_sha256"]:
        raise SystemExit("Kbuild changed")
    for name, digest in plan["external_headers"].items():
        if sha(ROOT / name) != digest:
            raise SystemExit("Header changed: " + name)
    shutil.copytree(PORT, out)
    shutil.copyfile(ROOT / "references/nx809j-msm-eva-source-abi/layout.c", out / "msm/eva/nx_layout.c")
    subprocess.run(["make", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
                    "KBUILD_GENDWARFKSYMS_STABLE=1", "M=" + str(out), "NX809J_ROOT=" + str(ROOT),
                    "msm/eva/nx_layout.o"], check=True)
    print(out / "msm/eva/nx_layout.o")


if __name__ == "__main__":
    main()
