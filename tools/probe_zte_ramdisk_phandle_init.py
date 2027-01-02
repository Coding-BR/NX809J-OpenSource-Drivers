#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare equivalent initialization forms for the ramdisk phandle argument."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from compare_ledtrig_functions import inspect

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "references/nx809j-ramdisk-lifecycle-review/baseline/zte_ramdisk_reboot.c"
SOURCE_SHA = "bdece456ab7193f6f4159bbfa7e77c2175d6c7de8db982ff1c952a88bef5a782"
STOCK_SHA = "598d5862b03a7f1fdc60318ca53fb6837716662c591991390e6f946aafb2d740"
CONFIG_SHA = "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    if (a.output.exists() or any(c in str(a.output) for c in " ()") or
            sha(SOURCE) != SOURCE_SHA or sha(a.stock) != STOCK_SHA or
            sha(a.kernel_out / ".config") != CONFIG_SHA):
        p.error("Use the pinned inputs and a new output directory")
    a.output.mkdir(parents=True)
    kernel = a.output / "kernel-out"
    shutil.copytree(a.kernel_out, kernel, symlinks=True)
    source = SOURCE.read_text()
    original = """\tstruct device_node *np;
\tstruct of_phandle_args args;
\tstruct reserved_mem *rmem;
\tint ret;

\tnp = data->dev->of_node;
\tmemset(&args, 0, sizeof(args));"""
    if source.count(original) != 1:
        p.error("Unexpected source layout")
    variants = {"baseline": original}
    for label, initializer in (("zero", "{ 0 }"), ("empty", "{ }"),
                               ("np", "{ .np = NULL }"), ("count", "{ .args_count = 0 }")):
        variants[label] = original.replace("struct of_phandle_args args;",
            "struct of_phandle_args args = " + initializer + ";").replace(
            "\n\tmemset(&args, 0, sizeof(args));", "")
    variants["initialized-node"] = original.replace(
        "struct device_node *np;", "struct device_node *np = data->dev->of_node;").replace(
        "\n\tnp = data->dev->of_node;", "")
    stock = inspect(a.stock)
    result = {}
    for label, replacement in variants.items():
        mod = a.output / label
        mod.mkdir()
        (mod / SOURCE.name).write_text(source.replace(original, replacement))
        shutil.copyfile(SOURCE.parent / "Makefile", mod / "Makefile")
        cmd = ["make", "-s", "-C", str(a.kernel_source), "O=" + str(kernel),
               "ARCH=arm64", "LLVM=1", "KBUILD_NOCMDDEP=1",
               "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
               "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=",
               "M=" + str(mod), "KCFLAGS=-fmacro-prefix-map=" + str(mod) + "=/nx809j/ramdisk",
               "zte_ramdisk_reboot.o"]
        with (mod / "build.log").open("w") as log:
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
        candidate = inspect(mod / "zte_ramdisk_reboot.o")
        matches = sorted(n for n in stock if n in candidate and
                         stock[n]["raw_sha256"] == candidate[n]["raw_sha256"] and
                         stock[n]["external_branches"] == candidate[n]["external_branches"])
        result[label] = {"matching_raw_functions": matches,
                         "phandle_function": candidate["zte_get_xbl_log_memory_region"]}
    report = {"source_sha256": SOURCE_SHA, "stock_sha256": STOCK_SHA,
              "config_sha256": CONFIG_SHA, "variants": result,
              "scope": "Object-only initialization comparison. No module loaded."}
    (a.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
