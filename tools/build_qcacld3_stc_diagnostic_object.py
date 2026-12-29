#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile an isolated STC diagnostic object using the recorded Kbuild command."""
import argparse
import os
from pathlib import Path
import shlex
import shutil
import subprocess

REL = Path("vendor/qcom/opensource/wlan/qcacld-3.0/components/dp/core/src/wlan_dp_stc.c")
PATCH = Path(__file__).resolve().parent.parent / "references/nx809j-qcacld3/stc-stock-init-diagnostic.patch"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--command-file", type=Path, required=True)
    parser.add_argument("--kernel-out", type=Path, required=True)
    parser.add_argument("--clang-bin", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    command = shlex.split(args.command_file.read_text().splitlines()[0].split(" := ", 1)[1])
    source = Path(command[-1]).resolve()
    if command[0] != "clang" or not str(source).endswith("/" + str(REL)) or "-o" not in command:
        raise ValueError("Unexpected Kbuild command")
    output = args.output.resolve()
    output.mkdir()
    patched = output / "source" / REL
    patched.parent.mkdir(parents=True)
    shutil.copyfile(source, patched)
    with PATCH.open("rb") as patch:
        subprocess.run(["patch", "--batch", "--fuzz=0", "-p1", "-d", str(output / "source")],
                       stdin=patch, check=True)
    command[-1] = str(patched)
    command[command.index("-o") + 1] = str(output / "wlan_dp_stc.o")
    for i, arg in enumerate(command):
        if arg.startswith("-Wp,-MMD,"):
            command[i] = "-Wp,-MMD," + str(output / "wlan_dp_stc.d")
    command.extend(["-iquote", str(source.parent)])
    env = os.environ.copy()
    env["PATH"] = str(args.clang_bin.resolve()) + os.pathsep + env["PATH"]
    subprocess.run(command, cwd=args.kernel_out.resolve(), env=env, check=True)
    print(output / "wlan_dp_stc.o")


if __name__ == "__main__":
    main()
