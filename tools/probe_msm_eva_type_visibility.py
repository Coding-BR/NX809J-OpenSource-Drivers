#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Measure how declaration-only type visibility affects the msm-eva export CRC."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

from compare_module_kcfi import inspect

ROOT = Path(__file__).resolve().parents[1]
PORT = ROOT / "variants/nx809j-msm-eva-port"
TRIALS = (
    (), ("msm_cvp_inst",), ("task_struct",), ("msm_cvp_core",), ("msm_cvp_drv",),
    ("synx_session",), ("cvp_dsp_fastrpc_driver_entry",),
    ("msm_cvp_inst", "task_struct"), ("msm_cvp_inst", "msm_cvp_core"),
    ("task_struct", "msm_cvp_core"),
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "stock", "candidate", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    a = parser.parse_args()
    kernel, build, stock, candidate, out = (
        getattr(a, n).resolve() for n in ("kernel", "kernel_out", "stock", "candidate", "output"))
    plan = json.loads((PORT / "sources.json").read_text())
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output path without spaces or parentheses")
    if sha(stock) != plan["stock_sha256"] or sha(build / ".config") != plan["kernel_config_sha256"]:
        raise SystemExit("Stock module or configuration changed")
    for name, spec in plan["files"].items():
        if sha(PORT / name) != spec["local_sha256"]:
            raise SystemExit("Source changed: " + name)
    if sha(PORT / "Kbuild") != plan["kbuild_sha256"]:
        raise SystemExit("Kbuild changed")
    for name, digest in plan["external_headers"].items():
        if sha(ROOT / name) != digest:
            raise SystemExit("External header changed: " + name)
    stock_exports = subprocess.check_output(["modprobe", "--show-exports", str(stock)], text=True)
    target = {n: c for c, n in (line.split() for line in stock_exports.splitlines())}["msm_cvp_open"]
    old, new = inspect(stock), inspect(candidate)
    shared = old.keys() & new.keys()
    differences = {n: [old[n], new[n]] for n in shared if old[n] != new[n]}
    if not shared:
        raise SystemExit("No shared KCFI tags")
    out.mkdir()
    results = []
    for types in TRIALS:
        label = "__".join(types) or "baseline"
        dest = out / label
        shutil.copytree(PORT, dest)
        source = dest / "msm/eva/msm_cvp_core.c"
        if types:
            with source.open("a") as stream:
                stream.write("\n#include <linux/android_kabi.h>\n")
                for name in types:
                    stream.write("ANDROID_KABI_DECLONLY(" + name + ");\n")
        command = ["make", "-j8", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
                   "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1", "M=" + str(dest),
                   "NX809J_ROOT=" + str(ROOT), "msm/eva/msm_cvp_core.o"]
        with (dest / "build.log").open("w") as log:
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
        cmd = (dest / "msm/eva/.msm_cvp_core.o.cmd").read_text()
        match = re.search(r"^#SYMVER msm_cvp_open (0x[0-9a-f]+)$", cmd, re.M)
        if not match:
            raise SystemExit("Missing generated CRC")
        results.append({"declaration_only": list(types), "crc": match[1], "matches_stock": match[1] == target})
    report = {"stock_sha256": sha(stock), "candidate_sha256": sha(candidate), "stock_crc": target,
              "shared_kcfi_tags": len(shared), "kcfi_differences": differences,
              "stock_only_tags": sorted(old.keys() - new.keys()),
              "candidate_only_tags": sorted(new.keys() - old.keys()),
              "msm_cvp_open_kcfi": [old.get("msm_cvp_open"), new.get("msm_cvp_open")],
              "trials": results, "device_test": False,
              "scope": "Visibility probes are diagnostic only. No rules are adopted in the candidate."}
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("Compared KCFI tags:", len(shared), "visibility probes:", len(results))


if __name__ == "__main__":
    main()
