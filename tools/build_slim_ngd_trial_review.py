#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Rebuild NGD twice using the pinned, previously source-generated CRC table."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-slim-qcom-ngd-qmi-source-partial"
SYMVERS_SHA = "75135efd140cfec1313f3f10a9852fd0b2e3361a44a94dba5af66f007dc03d21"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    p = subprocess.run(["modprobe", option, str(path)], capture_output=True, text=True)
    if p.returncode and not (not p.stdout and "No data available" in p.stderr):
        raise RuntimeError(p.stderr)
    return {name: crc.lower() for crc, name in (line.split() for line in p.stdout.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock", "providers", "symvers", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    kernel, kout, stock, providers, symvers, out = (getattr(a, n).resolve() for n in
        ("kernel_source", "kernel_out", "stock", "providers", "symvers", "output"))
    config = json.loads((REF / "diagnostic.json").read_text())
    assert sha(stock) == config["stock_sha256"] and sha(symvers) == SYMVERS_SHA
    sources = json.loads((REF / "sources.json").read_text())
    for entry in sources:
        assert sha(ROOT / entry["path"]) == entry["sha256"]
    for entry in json.loads((REF / "kernel-providers.json").read_text()) + config.get("included_kernel_sources", []):
        assert sha(kernel / entry["kernel_path"]) == entry["sha256"]
    imports = versions(stock, "--show-modversions")
    rows = [line.split() for line in symvers.read_text().splitlines() if line.strip()]
    assert len(rows) == len(imports) == 118
    assert {name: crc.lower() for crc, name, owner, *_ in rows} == imports
    checked = {}
    for crc, name, owner, *_ in rows:
        if owner == "vmlinux":
            continue
        if owner not in checked:
            checked[owner] = versions(providers / (owner + ".ko"), "--show-exports")
        assert checked[owner].get(name) == crc.lower(), name
    out.mkdir(parents=True, exist_ok=False)
    build = out / "kernel-out"
    shutil.copytree(kout, build, symlinks=True)
    for i in (1, 2):
        module = out / ("module-" + str(i))
        module.mkdir()
        for entry in sources:
            dest = module / entry["target"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / entry["path"], dest)
        flags = (f"-fmacro-prefix-map={module}={config['macro_prefix']} "
                 f"-fdebug-prefix-map={module}=../soc-repo/drivers/zte "
                 f"-fdebug-prefix-map={build}=../nx809j-kernel-out")
        for define in config["config_defines"]:
            flags += " -D" + define
        for directory in config["module_include_dirs"]:
            flags += " -I" + str(module / directory)
        for filename in config["module_forced_includes"]:
            flags += " -include " + str(module / filename)
        command = ["make", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
                   "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
                   "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=",
                   "M=" + str(module), "KCFLAGS=" + flags, "KBUILD_EXTRA_SYMBOLS=" + str(symvers), "modules"]
        with (out / f"build-{i}.log").open("w") as log:
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
        shutil.copyfile(module / "slim_qcom_ngd_ctrl.ko", out / f"build-{i}.ko")
    assert sha(out / "build-1.ko") == sha(out / "build-2.ko")
    assert versions(out / "build-1.ko", "--show-modversions") == imports
    for tool, options in (("compare_all_function_symbols", []), ("compare_module_runtime", ["--codetag-lines", "--named-bss"]),
                          ("compare_module_versions", []), ("compare_module_metadata", [])):
        command = [sys.executable, str(ROOT / "tools" / (tool + ".py")), "--stock", str(stock),
                   "--candidate", str(out / "build-1.ko"), *options]
        with (out / (tool + ".json")).open("w") as dest:
            subprocess.run(command, stdout=dest, check=True)
    runtime = json.loads((out / "compare_module_runtime.json").read_text())
    assert runtime["match"] and runtime["object_normalized_match"]
    functions = json.loads((out / "compare_all_function_symbols.json").read_text())
    metadata = json.loads((out / "compare_module_metadata.json").read_text())
    assert functions["match"] and functions["stock_symbols"] == 44
    assert all(x["match"] for x in metadata["metadata"].values())
    with (out / "kcfi.json").open("w") as dest:
        subprocess.run([sys.executable, str(ROOT / "tools/compare_module_kcfi.py"),
                        "--stock", str(stock), "--candidate", str(out / "build-1.ko")],
                       stdout=dest, check=True)
    kcfi = json.loads((out / "kcfi.json").read_text())
    assert kcfi["shared_tag_count"] == 33 and not kcfi["stock_only"] and not kcfi["candidate_only"]
    print("PASS two identical builds and 118 import CRCs", sha(out / "build-1.ko"))


if __name__ == "__main__":
    main()
