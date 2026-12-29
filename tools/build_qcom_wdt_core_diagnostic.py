#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile the adapted watchdog core as an offline, stock-CRC diagnostic."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, flag):
    lines = subprocess.check_output(["modprobe", flag, str(path)], text=True)
    return {name: crc for crc, name in (line.split()[:2] for line in lines.splitlines())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock-dir", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    a = parser.parse_args()
    a.output = a.output.resolve()
    source_entries = json.loads((ROOT / "references/nx809j-watchdog/reviewed/sources.json").read_text())
    soc_manifest = json.loads((ROOT / "references/nx809j-watchdog/qcom_soc_wdt.json").read_text())
    for entry in source_entries:
        if sha(ROOT / entry["local_path"]) != entry["sha256"]:
            raise SystemExit("Donor hash mismatch")
    adapted = source_entries[0]["adapted_source"]
    if sha(ROOT / adapted["local_path"]) != adapted["sha256"]:
        raise SystemExit("Adapted source hash mismatch")
    stock = a.stock_dir / "qcom_wdt_core.ko"
    if sha(stock) != soc_manifest["stock_provider"]["sha256"]:
        raise SystemExit("Stock core hash mismatch")
    a.output.mkdir()
    out = a.output / "kernel-out"
    shutil.copytree(a.kernel_out, out, symlinks=True)
    module = a.output / "module"
    module.mkdir()
    shutil.copyfile(ROOT / adapted["local_path"], module / "qcom_wdt_core.c")
    inc = module / "include/soc/qcom"
    inc.mkdir(parents=True)
    header = next(e for e in soc_manifest["sources"] if e["path"].endswith("watchdog.h"))
    if sha(ROOT / header["local_path"]) != header["sha256"]:
        raise SystemExit("Header hash mismatch")
    shutil.copyfile(ROOT / header["local_path"], inc / "watchdog.h")
    for patch_item in soc_manifest["patches"]:
        if not patch_item["path"].endswith("watchdog.h"):
            continue
        path = inc / "watchdog.h"
        text = path.read_text()
        if text.count(patch_item["before"]) != 1:
            raise SystemExit("Header patch mismatch")
        path.write_text(text.replace(patch_item["before"], patch_item["after"]))
    shutil.copyfile(ROOT / source_entries[1]["local_path"], inc / "minidump.h")
    (module / "Makefile").write_text(
        "obj-m += qcom_wdt_core.o\nccflags-y += -I$(src)/include -DCONFIG_QCOM_WDT_CORE=1\n")
    imports = versions(stock, "--show-modversions")
    symvers = a.output / "stock-diagnostic.symvers"
    symvers.write_text("".join(f"{crc}\t{name}\tvmlinux\tEXPORT_SYMBOL\t\n"
                               for name, crc in imports.items()))
    flags = "-DCONFIG_QCOM_WATCHDOG_BARK_TIME=11000 -DCONFIG_QCOM_WATCHDOG_PET_TIME=9360 "
    flags += "-DCONFIG_QCOM_WATCHDOG_IPI_PING=1 -DCONFIG_QCOM_WATCHDOG_WAKEUP_ENABLE=1"
    cmd = ["make", "-C", str(a.kernel_source.resolve()), "O=" + str(out), "ARCH=arm64", "LLVM=1",
           "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1", "CONFIG_DEBUG_INFO_BTF=",
           "CONFIG_DEBUG_INFO_BTF_MODULES=", "M=" + str(module), "KCFLAGS=" + flags,
           "KBUILD_EXTRA_SYMBOLS=" + str(symvers), "KBUILD_MODPOST_WARN=1", "modules"]
    with (a.output / "build.log").open("w") as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
    candidate = module / "qcom_wdt_core.ko"
    functions = subprocess.check_output(
        [sys.executable, str(ROOT / "tools/compare_ledtrig_functions.py"), "--stock", str(stock),
         "--candidate", str(candidate)], text=True)
    (a.output / "functions.json").write_text(functions)
    items = json.loads(functions)
    matching = sum(bool(x["stock"] and x["candidate"] and
                        x["stock"]["raw_sha256"] == x["candidate"]["raw_sha256"] and
                        x["direct_external_branches_match"]) for x in items.values())
    report = {"stock_sha256": sha(stock), "candidate_sha256": sha(candidate),
              "matching_raw_functions": matching, "function_count": len(items),
              "scope": "Diagnostic only. Stock import CRCs and inferred configuration were used.",
              "state": "partial_diagnostic", "device_test": False}
    (a.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
