#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Reproduce the SCMI client twice using source-verified kernel CRCs. No device access."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-qcom-scmi-client-source-abi"
STOCK = "b211cf9426551296497b1a2d291e6cb41b947c9bdbe3fa123b9f99d64c73ee7d"
CONFIG = "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "clang-bin", "stock", "kernel-crcs", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    for name, value in vars(a).items():
        setattr(a, name, value.resolve())
    if a.output.exists() or any(c in str(a.output) for c in " ()"):
        p.error("Use a new output path without spaces or parentheses")
    if sha(a.stock) != STOCK or sha(a.kernel_out / ".config") != CONFIG:
        p.error("Unexpected stock or kernel configuration")
    plan = json.loads((REF / "device-kernel-crc-plan-20270102.json").read_text())
    expected = {n: c for obj in plan["objects"] for n, c in obj["symbols"].items()}
    rows = [l.split("\t") for l in a.kernel_crcs.read_text().splitlines()]
    if len(rows) != len(expected) or {r[1]: r[0] for r in rows} != expected:
        p.error("Source-built CRC table differs from the verified plan")
    spec = json.loads((REF / "sources.json").read_text())
    if any(sha(ROOT / e["path"]) != e["sha256"] for e in spec):
        p.error("Pinned SCMI client source changed")
    env = os.environ.copy()
    env["PATH"] = str(a.clang_bin) + os.pathsep + env["PATH"]
    env["LD_LIBRARY_PATH"] = str(a.clang_bin.parent / "lib") + os.pathsep + env.get("LD_LIBRARY_PATH", "")
    a.output.mkdir(parents=True)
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
        config = kernel_out / ".config"
        text = config.read_text()
        if text.count('CONFIG_LOCALVERSION="-4k"') != 1:
            p.error("Unexpected local version")
        config.write_text(text.replace('CONFIG_LOCALVERSION="-4k"', 'CONFIG_LOCALVERSION="-maybe-dirty-4k"'))
        base = ["make", "-C", str(a.kernel), "O=" + str(kernel_out), "ARCH=arm64", "LLVM=1"]
        for stage, args in (
            ("sync", ["syncconfig"]), ("prepare", ["prepare"]),
            ("module", ["KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
                        "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=",
                        "M=" + str(module), "KBUILD_EXTRA_SYMBOLS=" + str(a.kernel_crcs),
                        "KCFLAGS=-ffile-prefix-map=" + str(module) + "=../soc-repo " +
                        "-fdebug-prefix-map=" + str(kernel_out) + "=../nx809j-kernel-out " +
                        "-fdebug-compilation-dir=../nx809j-kernel-out", "modules"]),
        ):
            with (folder / (stage + ".log")).open("w") as log:
                subprocess.run(base + args, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
        modules.append(module / "qcom_scmi_client.ko")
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
              "build_sha256": hashes, "identical": True, "localversion": "-maybe-dirty-4k",
              "device_access": False, "device_test": False}
    (a.output / "build-review.json").write_text(json.dumps(report, indent=2) + "\n")
    print("Reproduced SCMI client module:", hashes[0])


if __name__ == "__main__":
    main()
