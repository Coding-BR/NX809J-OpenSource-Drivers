#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile an isolated object with the two inferred QCACLD profile settings."""
import argparse
import os
from pathlib import Path
import shlex
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--command-file", type=Path, required=True)
    parser.add_argument("--kernel-out", type=Path, required=True)
    parser.add_argument("--clang-bin", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    command = shlex.split(args.command_file.read_text().splitlines()[0].split(" := ", 1)[1])
    if command[0] != "clang" or "-o" not in command:
        raise ValueError("Unexpected Kbuild command")
    output = args.output_dir.resolve()
    output.mkdir(exist_ok=True)
    name = Path(command[-1]).stem
    obj = output / (name + ".o")
    if obj.exists():
        raise FileExistsError(obj)
    command = [x for x in command if x != "-DDBR_HOLD_LARGE_MEM"
               and not x.startswith("-DPMO_WOW_FILTERS_MAX=")]
    command[command.index("-o") + 1] = str(obj)
    for i, arg in enumerate(command):
        if arg.startswith("-Wp,-MMD,"):
            command[i] = "-Wp,-MMD," + str(output / (name + ".d"))
    command.append("-DPMO_WOW_FILTERS_MAX=32")
    env = os.environ.copy()
    env["PATH"] = str(args.clang_bin.resolve()) + os.pathsep + env["PATH"]
    subprocess.run(command, cwd=args.kernel_out.resolve(), env=env, check=True)
    print(obj)


if __name__ == "__main__":
    main()
