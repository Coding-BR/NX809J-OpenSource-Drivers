#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile layout constants for the FastRPC emulation harness."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PORT = ROOT / "variants/nx809j-fastrpc-port"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--device-config", action="store_true")
    a = p.parse_args()
    kernel, build, out = (x.resolve() for x in (a.kernel, a.kernel_out, a.output))
    plan = json.loads((PORT / "sources.json").read_text())
    digest = hashlib.sha256((build / ".config").read_bytes()).hexdigest()
    if digest != ("693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b" if a.device_config else plan["kernel_config_sha256"]):
        raise SystemExit("Kernel configuration differs")
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output directory without spaces or parentheses")
    shutil.copytree(PORT, out)
    shutil.copyfile(ROOT / "references/nx809j-fastrpc-source-review/layout.c", out / "fastrpc_layout.c")
    with (out / "Kbuild").open("a") as f:
        f.write("\nobj-m += fastrpc_layout.o\n")
    subprocess.run(["make", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
                    "KBUILD_GENDWARFKSYMS_STABLE=1", "M=" + str(out),
                    "NX809J_ROOT=" + str(ROOT), "fastrpc_layout.o"], check=True)
    print(out / "fastrpc_layout.o")


if __name__ == "__main__":
    main()
