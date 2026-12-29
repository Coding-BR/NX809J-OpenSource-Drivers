#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Replay a trusted Kbuild compile command into a new isolated directory."""
import argparse
import hashlib
import os
from pathlib import Path
import shlex
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "command-file", "kernel-out", "clang-bin", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    patch = root / "references/nx809j-qcacld3/vendor-config-limit.patch"
    source = args.source.resolve()
    command = shlex.split(args.command_file.read_text().splitlines()[0].split(" := ", 1)[1])
    if (source.name != "wlan_hdd_cfg80211.c" or Path(command[-1]).resolve() != source
            or command.count("-o") != 1 or sum(a.startswith("-Wp,-MMD,") for a in command) != 1):
        raise ValueError("Unexpected Kbuild command")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    patched = out / source.name
    subprocess.run(["patch", "--batch", "--fuzz=0", "--output", str(patched),
                    str(source), str(patch)], check=True)
    command[-1] = str(patched)
    command[command.index("-o") + 1] = str(out / "wlan_hdd_cfg80211.o")
    command = ["-Wp,-MMD," + str(out / "deps.d") if a.startswith("-Wp,-MMD,") else a
               for a in command]
    command += ["-iquote", str(source.parent)]
    env = os.environ.copy()
    env["PATH"] = str(args.clang_bin.resolve()) + os.pathsep + env["PATH"]
    subprocess.run(command, cwd=args.kernel_out.resolve(), env=env, check=True)
    print("Compiled isolated object", out / "wlan_hdd_cfg80211.o")


if __name__ == "__main__":
    main()
