#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Regenerate the PCIe SSR export CRC from the reviewed remoteproc source."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    output = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc.lower() for crc, name in (line.split() for line in output.splitlines())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock-pci", "stock-provider", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    kernel, build = args.kernel_source.resolve(), args.kernel_out.resolve()
    out = args.output.resolve()
    config = json.loads((ROOT / "validation/kernel-config-device-review-20270101.json").read_text())
    if sha(build / ".config") != config["inputs"]["prepared"]["text_sha256"]:
        raise SystemExit("Unexpected kernel configuration")
    pci = json.loads((ROOT / "validation/pci-msm-drv-source-crc-audit.json").read_text())
    provider = json.loads((ROOT / "validation/rproc-qcom-common-ssr-order-candidate.json").read_text())
    if sha(args.stock_pci) != pci["stock_sha256"] or sha(args.stock_provider) != provider["stock_sha256"]:
        raise SystemExit("Unexpected stock module")
    ref = json.loads((ROOT / "references/nx809j-rproc-qcom-common-ssr-order/sources.json").read_text())
    for key in ("base", "candidate"):
        if sha(ROOT / ref[key + "_path"]) != ref[key + "_sha256"]:
            raise SystemExit("Source hash mismatch: " + key)
    for row in json.loads((ROOT / "references/nx809j-rproc-qcom-common-source-abi/sources.json").read_text()):
        if sha(ROOT / row["path"]) != row["sha256"]:
            raise SystemExit("Source hash mismatch: " + row["path"])
    symbol = "qcom_register_early_ssr_notifier"
    expected = versions(args.stock_pci, "--show-modversions").get(symbol)
    if not expected or versions(args.stock_provider, "--show-exports").get(symbol) != expected:
        raise SystemExit("Stock import and provider export do not match")
    out.mkdir(parents=True, exist_ok=False)
    hashes, crcs = [], []
    for label in ("first", "second"):
        folder = out / label
        folder.mkdir()
        module = folder / "module"
        shutil.copytree(ROOT / "drivers/rproc_qcom_common", module)
        shutil.copyfile(ROOT / ref["candidate_path"], module / "qcom_common.c")
        flags = (f"-fmacro-prefix-map={module}=../soc-repo/drivers/remoteproc "
                 f"-fdebug-prefix-map={module}=../soc-repo/drivers/remoteproc "
                 f"-fdebug-prefix-map={build}=../nx809j-kernel-out "
                 f"-I{module}/include -I{module} -I{kernel} -I{kernel}/drivers/remoteproc "
                 f"-include {module}/include/linux/remoteproc/qcom_rproc.h "
                 f"-include {module}/include/linux/rpmsg/qcom_glink.h "
                 f"-include {module}/include/linux/rpmsg/qcom_smd.h "
                 "-DCONFIG_RPROC_SSR_NOTIF_TIMEOUT=10000 -DCONFIG_QCOM_RPROC_COMMON=1 "
                 "-DCONFIG_RPMSG_QCOM_GLINK=1 -DCONFIG_RPMSG_QCOM_GLINK_SMEM=1 -DCONFIG_RPMSG_QCOM_SMD=1")
        command = ["make", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
                   "HOSTCC=gcc", "HOSTCXX=g++", "HOSTCFLAGS=-std=gnu11 -Wno-error=discarded-qualifiers",
                   "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
                   "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=",
                   "M=" + str(module), "KCFLAGS=" + flags, "qcom_common.o"]
        with (folder / "build.log").open("w") as log:
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
        obj = module / "qcom_common.o"
        result = subprocess.run([str(build / "scripts/gendwarfksyms/gendwarfksyms"), "-s", str(obj)],
                                input=symbol + "\n", text=True, capture_output=True, check=True)
        tag, name, crc = result.stdout.strip().split()
        if tag != "#SYMVER" or name != symbol:
            raise SystemExit("Unexpected generated symbol")
        hashes.append(sha(obj))
        crcs.append(f"0x{int(crc, 16):08x}")
    report = dict(scope="One source-built export CRC. Provider runtime and hardware are not validated.",
                  symbol=symbol, stock_crc=expected, generated_crcs=crcs,
                  matching=all(crc == expected for crc in crcs), object_sha256=hashes,
                  reproducible=hashes[0] == hashes[1], config_sha256=sha(build / ".config"),
                  source_sha256=ref["candidate_sha256"], stock_pci_sha256=sha(args.stock_pci),
                  stock_provider_sha256=sha(args.stock_provider))
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("SSR export CRC:", crcs, "reproducible:", report["reproducible"])
    if not report["matching"] or not report["reproducible"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
