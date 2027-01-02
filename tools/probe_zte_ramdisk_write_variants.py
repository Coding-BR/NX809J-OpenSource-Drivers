#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile control-flow variants offline and compare their ARM64 function bodies."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from compare_ledtrig_functions import inspect

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "references/nx809j-ramdisk-lifecycle-review/baseline/zte_ramdisk_reboot.c"
STOCK = "598d5862b03a7f1fdc60318ca53fb6837716662c591991390e6f946aafb2d740"
SOURCE_SHA = "bdece456ab7193f6f4159bbfa7e77c2175d6c7de8db982ff1c952a88bef5a782"
CONFIG = "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock", "symvers", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    for key, value in vars(a).items():
        setattr(a, key, value.resolve())
    if (a.output.exists() or any(c in str(a.output) for c in " ()")
            or sha(a.stock) != STOCK or sha(SOURCE) != SOURCE_SHA
            or sha(a.kernel_out / ".config") != CONFIG):
        p.error("Unexpected input or output path")
    compiler = subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]
    if "12833971" not in compiler:
        p.error("Unexpected Clang build")
    original = """\tstruct zte_ramdisk_reboot_data *data = ramdisk_rb;

\tif (len != 1 || !ptr || !data)
\t\treturn -1;"""
    source = SOURCE.read_text()
    if source.count(original) != 1:
        p.error("Unexpected source layout")
    variants = {
        "baseline": original,
        "ptr-first": original.replace("len != 1 || !ptr", "!ptr || len != 1"),
        "data-first": original.replace("len != 1 || !ptr || !data", "!data || len != 1 || !ptr"),
        "separate": """\tstruct zte_ramdisk_reboot_data *data = ramdisk_rb;

\tif (len != 1)
\t\treturn -1;
\tif (!ptr)
\t\treturn -1;
\tif (!data)
\t\treturn -1;""",
        "defer-data": """\tstruct zte_ramdisk_reboot_data *data;

\tif (len != 1 || !ptr)
\t\treturn -1;
\tdata = ramdisk_rb;
\tif (!data)
\t\treturn -1;""",
        "defer-separate": """\tstruct zte_ramdisk_reboot_data *data;

\tif (len != 1)
\t\treturn -1;
\tif (!ptr)
\t\treturn -1;
\tdata = ramdisk_rb;
\tif (!data)
\t\treturn -1;""",
    }
    for mask in range(1, 8):
        terms = ["len != 1", "!ptr", "!data"]
        terms = ["unlikely(" + x + ")" if mask & (1 << i) else x for i, x in enumerate(terms)]
        variants["unlikely-" + str(mask)] = original.replace("len != 1 || !ptr || !data", " || ".join(terms))
    for mask in range(1, 4):
        terms = ["len != 1", "!ptr"]
        terms = ["unlikely(" + x + ")" if mask & (1 << i) else x for i, x in enumerate(terms)]
        variants["deferred-unlikely-" + str(mask)] = variants["defer-data"].replace(
            "len != 1 || !ptr", " || ".join(terms)).replace("if (!data)", "if (unlikely(!data))")
    a.output.mkdir(parents=True)
    kernel, module = a.output / "kernel-out", a.output / "module"
    shutil.copytree(a.kernel_out, kernel, symlinks=True)
    module.mkdir()
    shutil.copyfile(SOURCE.parent / "Makefile", module / "Makefile")
    stock = inspect(a.stock)
    results = {}
    for label, replacement in variants.items():
        (module / SOURCE.name).write_text(source.replace(original, replacement))
        flags = (f"-fmacro-prefix-map={module}=../soc-repo/drivers/vendor/common/zte_ramdisk_reboot "
                 f"-fdebug-prefix-map={module}=../soc-repo/drivers/soc/qcom/zte "
                 f"-fdebug-prefix-map={kernel}=../nx809j-kernel-out -I{module}")
        cmd = ["make", "-s", "-C", str(a.kernel_source), "O=" + str(kernel), "ARCH=arm64", "LLVM=1",
               "KBUILD_NOCMDDEP=1", "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
               "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=", "M=" + str(module),
               "KCFLAGS=" + flags, "KBUILD_EXTRA_SYMBOLS=" + str(a.symvers), "modules"]
        with (a.output / (label + ".log")).open("w") as log:
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
        candidate = inspect(module / "zte_ramdisk_reboot.ko")
        matches = sorted(n for n, s in stock.items() if n in candidate
                         and s["raw_sha256"] == candidate[n]["raw_sha256"]
                         and s["external_branches"] == candidate[n]["external_branches"])
        results[label] = {"matching_raw_functions": matches,
                          "write_matches": "zte_ramdisk_reboot_write" in matches}
    report = {"stock_sha256": STOCK, "source_sha256": SOURCE_SHA, "compiler": compiler,
              "variants": results, "scope": "Control-flow experiments only. No source variant was installed."}
    (a.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
