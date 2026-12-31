#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build scoped remoteproc and WALT objects in a new offline directory."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from audit_qcacld3_last_providers import ROOT, audit, sha


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock-dir", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    kernel, out = a.kernel_source.resolve(), a.output.resolve()
    if "12833971" not in subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]:
        raise SystemExit("Android Clang 12833971 required")
    out.mkdir(parents=True, exist_ok=False)
    shutil.copytree(a.kernel_out, out / "kernel-out", symlinks=True)
    rproc = out / "rproc"
    shutil.copytree(ROOT / "drivers/rproc_qcom_common", rproc)
    source = json.loads((ROOT / "references/nx809j-rproc-qcom-common-ssr-order/sources.json").read_text())
    if sha(ROOT / source["candidate_path"]) != source["candidate_sha256"]:
        raise SystemExit("Remoteproc variant changed")
    shutil.copyfile(ROOT / source["candidate_path"], rproc / "qcom_common.c")
    flags = (f"-fmacro-prefix-map={rproc}=../soc-repo/drivers/remoteproc "
             f"-fdebug-prefix-map={rproc}=../soc-repo/drivers/remoteproc "
             f"-fdebug-prefix-map={out}/kernel-out=../nx809j-kernel-out "
             f"-I{rproc}/include -I{rproc} -I{kernel} -I{kernel}/drivers/remoteproc "
             f"-include {rproc}/include/linux/remoteproc/qcom_rproc.h "
             f"-include {rproc}/include/linux/rpmsg/qcom_glink.h "
             f"-include {rproc}/include/linux/rpmsg/qcom_smd.h "
             "-DCONFIG_RPROC_SSR_NOTIF_TIMEOUT=10000 -DCONFIG_QCOM_RPROC_COMMON=1 "
             "-DCONFIG_RPMSG_QCOM_GLINK=1 -DCONFIG_RPMSG_QCOM_GLINK_SMEM=1 -DCONFIG_RPMSG_QCOM_SMD=1")
    make = ["make", "-j4", "-C", str(kernel), "O=" + str(out / "kernel-out"),
            "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
            "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES="]
    with (out / "rproc-build.log").open("w") as log:
        subprocess.run(make + ["M=" + str(rproc), "KCFLAGS=" + flags, "qcom_common.o"],
                       stdout=log, stderr=subprocess.STDOUT, check=True)
    ref = ROOT / "references/nx809j-sched-walt-source-review"
    manifest, config = (json.loads((ref / name).read_text()) for name in ("source-manifest.json", "build.json"))
    for row in manifest["files"]:
        src = ROOT / row["local_path"]
        if sha(src) != row["sha256"]:
            raise SystemExit("WALT source changed: " + row["path"])
        dest = out / "walt-source" / row["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
    walt = out / "walt-source/kernel/sched/walt"
    (walt / "Makefile").write_text(
        "obj-m += sched-walt.o\nsched-walt-y := " + " ".join(n + ".o" for n in config["module_sources"]) + "\n"
        + f"ccflags-y += -I$(src) -I$(src)/.. -I$(src)/../../../include -I{kernel} "
          f"-I{kernel}/kernel/sched -DCONFIG_SCHED_WALT=1 -Wno-error=unused-function\n")
    with (out / "walt-build.log").open("w") as log:
        subprocess.run(make + ["M=" + str(walt), "walt.o"], stdout=log, stderr=subprocess.STDOUT, check=True)
    result = audit(a.stock_dir.resolve(), out)
    if not all(r["raw_match"] and r["kcfi_match"] and r["direct_references_match"]
               for r in result["symbols"].values()):
        raise SystemExit("Scoped provider comparison failed")
    (out / "audit.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print("Verified scoped symbols:", len(result["symbols"]))


if __name__ == "__main__":
    main()
