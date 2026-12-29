#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Stage and build the public WCN6740 MHI source for offline comparison only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "references/google-wcn6740-mhi/sources.json"
IPC = ROOT / "references/nx809j-mhi-dev-uci/ipc_logging.h"
IPC_SHA = "bd844816a83ec14c872fa3cfe74f4f1c906ea81a27f255b20c6e3bf36d76fd72"
CORE = ("init.c", "main.c", "pm.c", "boot.c", "misc.c", "internal.h", "misc.h")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replace_once(path, old, new):
    text = path.read_text()
    if text.count(old) != 1:
        raise ValueError(f"Unexpected source for {path.name}: {old}")
    path.write_text(text.replace(old, new))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "clang-bin", "symvers", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text())
    source = ROOT / manifest["local_root"]
    for entry in manifest["files"]:
        if sha(source / entry["path"]) != entry["sha256"]:
            raise ValueError("Source hash mismatch: " + entry["path"])
    if sha(IPC) != IPC_SHA:
        raise ValueError("IPC header hash mismatch")
    out = args.output.resolve()
    if out.exists():
        raise ValueError("Output must be a new directory")
    out.mkdir(parents=True)
    module = out / "module"
    include = out / "include/linux"
    module.mkdir()
    include.mkdir(parents=True)
    for name in CORE:
        shutil.copyfile(source / "mhi/core" / name, module / name)
    for name in ("mhi.h", "mhi_misc.h"):
        shutil.copyfile(source / "inc" / name, include / name)
    shutil.copyfile(IPC, include / "ipc_logging.h")
    replace_once(module / "internal.h", "prandom_u32_max(bmsk)", "get_random_u32_below(bmsk)")
    replace_once(module / "init.c", "mhi_uevent(struct device *dev",
                 "mhi_uevent(const struct device *dev")
    replace_once(module / "init.c", "mhi_match(struct device *dev, struct device_driver *drv)",
                 "mhi_match(struct device *dev, const struct device_driver *drv)")
    (module / "Makefile").write_text(
        "obj-m += mhi.o\nmhi-y := init.o main.o pm.o boot.o misc.o\n"
        "ccflags-y += -DCONFIG_MHI_BUS_MISC=1\n")
    env = os.environ.copy()
    env["PATH"] = str(args.clang_bin.resolve()) + os.pathsep + env["PATH"]
    command = [
        "make", "-C", str(args.kernel_source.resolve()),
        "O=" + str(args.kernel_out.resolve()), "ARCH=arm64", "LLVM=1",
        "KBUILD_GENDWARFKSYMS_STABLE=1", "M=" + str(module),
        "NOSTDINC_FLAGS=-nostdinc -I" + str(out / "include"),
        "KCFLAGS=-Wno-error=unused-but-set-parameter",
        "KBUILD_EXTRA_SYMBOLS=" + str(args.symvers.resolve()), "modules",
    ]
    (out / "command.json").write_text(json.dumps(command, indent=2) + "\n")
    with (out / "build.log").open("w") as log:
        subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
    print(module / "mhi.ko")


if __name__ == "__main__":
    main()
