#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Reproduce the PMU library with source-verified kernel and module providers."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-qcom-pmu-lib-source-abi"
STOCK = "eedbc9bae42413ca22cf3df86a09cfc0b7da0cce8cb346fe1b1a88431e4c9fe7"
CONFIG = "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"
PROVIDERS = {"get_qcom_scmi_device": "qcom_scmi_client",
             "qcom_llcc_pmu_hw_type": "qcom_llcc_pmu"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    return [line.split("\t") for line in path.read_text().splitlines()]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "clang-bin", "stock", "kernel-crcs",
                 "scmi-symvers", "llcc-symvers", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    for name, value in vars(a).items():
        setattr(a, name, value.resolve())
    if a.output.exists() or any(c in str(a.output) for c in " ()"):
        p.error("Use a new output path without spaces or parentheses")
    if sha(a.stock) != STOCK or sha(a.kernel_out / ".config") != CONFIG:
        p.error("Unexpected stock or kernel configuration")
    plan = json.loads((REF / "device-kernel-crc-plan-20270102.json").read_text())
    kernel_expected = {n: c for obj in plan["objects"] for n, c in obj["symbols"].items()}
    kernel_rows = rows(a.kernel_crcs)
    if {r[1]: r[0] for r in kernel_rows} != kernel_expected or len(kernel_rows) != len(kernel_expected):
        p.error("Kernel source CRCs differ from plan")
    versions = subprocess.check_output(["modprobe", "--show-modversions", str(a.stock)], text=True)
    stock_imports = {n: c for c, n in (l.split() for l in versions.splitlines())}
    combined = list(kernel_rows)
    for path, owner in ((a.scmi_symvers, "qcom_scmi_client"), (a.llcc_symvers, "qcom_llcc_pmu")):
        for name, expected_owner in PROVIDERS.items():
            if owner != expected_owner:
                continue
            matches = [r for r in rows(path) if r[1] == name]
            if (len(matches) != 1 or matches[0][0] != stock_imports.get(name)
                    or Path(matches[0][2]).name != owner or matches[0][3] != "EXPORT_SYMBOL_GPL"
                    or matches[0][4]):
                p.error("Source provider export differs: " + name)
            combined.append([matches[0][0], name, owner, matches[0][3], matches[0][4]])
    if {r[1]: r[0] for r in combined} != stock_imports or len(combined) != len(stock_imports):
        p.error("Provider CRC coverage differs from stock imports")
    spec = json.loads((REF / "sources.json").read_text())
    if any(sha(ROOT / e["path"]) != e["sha256"] for e in spec):
        p.error("Pinned PMU library source changed")
    config = json.loads((REF / "diagnostic.json").read_text())
    env = os.environ.copy()
    env["PATH"] = str(a.clang_bin) + os.pathsep + env["PATH"]
    env["LD_LIBRARY_PATH"] = str(a.clang_bin.parent / "lib") + os.pathsep + env.get("LD_LIBRARY_PATH", "")
    a.output.mkdir(parents=True)
    symvers = a.output / "providers.symvers"
    symvers.write_text("".join("\t".join(r) + "\n" for r in combined))
    modules = []
    for label in ("a", "b"):
        folder = a.output / label
        folder.mkdir()
        kernel_out, module = folder / "kernel-out", folder / "module"
        shutil.copytree(a.kernel_out, kernel_out, symlinks=True)
        module.mkdir()
        for entry in spec:
            target = module / ("Kbuild" if entry["target"] == "Makefile" else entry["target"])
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / entry["path"], target)
        conf = kernel_out / ".config"
        text = conf.read_text()
        if text.count('CONFIG_LOCALVERSION="-4k"') != 1:
            p.error("Unexpected local version")
        conf.write_text(text.replace('CONFIG_LOCALVERSION="-4k"', 'CONFIG_LOCALVERSION="-maybe-dirty-4k"'))
        base = ["make", "-C", str(a.kernel), "O=" + str(kernel_out), "ARCH=arm64", "LLVM=1"]
        flags = (f"-fmacro-prefix-map={module}=../soc-repo -fdebug-prefix-map={module}=../soc-repo/drivers/zte "
                 f"-fdebug-prefix-map={kernel_out}=../nx809j-kernel-out")
        for define in config["config_defines"]:
            flags += " -D" + define
        for directory in config["module_include_dirs"]:
            flags += " -I" + str(module / directory)
        for stage, args in (("sync", ["syncconfig"]), ("prepare", ["prepare"]),
                            ("module", ["KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
                                        "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=",
                                        "M=" + str(module), "KBUILD_EXTRA_SYMBOLS=" + str(symvers),
                                        "KCFLAGS=" + flags, "modules"])):
            with (folder / (stage + ".log")).open("w") as log:
                subprocess.run(base + args, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
        modules.append(module / "qcom-pmu-lib.ko")
    hashes = [sha(m) for m in modules]
    if hashes[0] != hashes[1]:
        raise SystemExit("Independent builds differ")
    for label, tool, options in (
        ("functions", "compare_ledtrig_functions.py", []),
        ("runtime", "compare_module_runtime.py", ["--codetag-lines"]),
        ("metadata", "compare_module_metadata.py", []),
        ("versions", "compare_module_versions.py", []),
        ("kcfi", "compare_module_kcfi.py", []),
    ):
        raw = subprocess.check_output([sys.executable, str(ROOT / "tools" / tool),
                                       "--stock", str(a.stock), "--candidate", str(modules[0]), *options], text=True)
        (a.output / (label + ".json")).write_text(raw)
    report = {"stock_sha256": STOCK, "source_crcs_sha256": sha(a.kernel_crcs),
              "provider_symvers_sha256": sha(symvers), "build_sha256": hashes,
              "identical": True, "localversion": "-maybe-dirty-4k",
              "device_access": False, "device_test": False}
    (a.output / "build-review.json").write_text(json.dumps(report, indent=2) + "\n")
    print("Reproduced PMU library:", hashes[0])


if __name__ == "__main__":
    main()
