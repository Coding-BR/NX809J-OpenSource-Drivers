#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build and compare qcom_iommu_debug offline. Never load the module."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-qcom-iommu-debug"
PORT = ROOT / "drivers/qcom-iommu-debug"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(args, log):
    with log.open("w") as f:
        subprocess.run([str(x) for x in args], stdout=f, stderr=subprocess.STDOUT, check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "stock", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    kernel, build, stock, out = (getattr(a, n).resolve()
                                for n in ("kernel", "kernel_out", "stock", "output"))
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output path without spaces or parentheses")
    plan = json.loads((REF / "sources.json").read_text())
    if sha(stock) != plan["stock_sha256"] or sha(REF / "adaptation.patch") != plan["patch_sha256"]:
        raise SystemExit("Stock or patch hash mismatch")
    if sha(PORT / "Kbuild") != plan["kbuild_sha256"]:
        raise SystemExit("Kbuild hash mismatch")
    for entry in plan["files"]:
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise SystemExit("Source hash mismatch: " + entry["path"])
        if "upstream_path" in entry and sha(ROOT / entry["upstream_path"]) != entry["upstream_sha256"]:
            raise SystemExit("Upstream hash mismatch: " + entry["upstream_path"])
    provider_plan = json.loads((ROOT / plan["provider_manifest"]).read_text())
    for entry in provider_plan:
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise SystemExit("Provider source hash mismatch: " + entry["path"])
    out.mkdir(parents=True)
    port, provider = out / "candidate", out / "provider"
    shutil.copytree(PORT, port)
    shutil.copytree(ROOT / "variants/oneplus-reference/qcom_iommu_util", provider)
    (provider / "Kbuild").write_text(
        "obj-m += qcom-iommu-util.o\n"
        "ccflags-y += -I$(src) -I$(src)/include -I$(srctree) -DCONFIG_QCOM_IOMMU_UTIL_MODULE=1\n")
    make = ["make", "-j8", "-C", kernel, "O=" + str(build), "ARCH=arm64", "LLVM=1",
            "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
            "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES="]
    run(make + ["M=" + str(port), "qcom_iommu_debug.o"], out / "candidate-build.log")
    run(make + ["M=" + str(provider), "qcom-iommu-util.o"], out / "provider-build.log")
    (provider / "qcom-iommu-util.mod").write_text(str(provider / "qcom-iommu-util.o") + "\n")
    run([build / "scripts/mod/modpost", "-M", "-m", "-w", "-o", out / "provider.symvers",
         provider / "qcom-iommu-util.o"], out / "provider-modpost.log")
    run(make + [x["target"] for x in json.loads((REF / "kernel-extra.json").read_text())],
        out / "kernel-extra-build.log")
    run([sys.executable, ROOT / "tools/collect_kernel_import_crc.py", kernel, build,
         port / "qcom_iommu_debug.o", stock, out / "kernel-crcs.json",
         "--build", "--build-log", out / "kernel-build.log"], out / "kernel-crc-review.log")
    run([sys.executable, ROOT / "tools/build_source_kernel_symvers.py", "--kernel", kernel,
         "--build", build, "--report", out / "kernel-crcs.json", "--extra", REF / "kernel-extra.json",
         "--stock", stock, "--output", out / "kernel.symvers"], out / "kernel-symvers.log")
    expected = {n: c.lower() for c, n in (line.split() for line in subprocess.check_output(
        ["modprobe", "--show-modversions", str(stock)], text=True).splitlines())}
    rows = {}
    for line in (out / "kernel.symvers").read_text().splitlines():
        crc, name, owner, kind, ns = line.split("\t")
        rows[name] = (crc, name, Path(owner).name, kind, ns)
    line = next(x for x in (out / "provider.symvers").read_text().splitlines()
                if "\tqcom_iommu_iova_to_phys_hard\t" in x)
    crc, name, _, kind, ns = line.split("\t")
    rows[name] = (crc, name, "qcom_iommu_util", kind, ns)
    if {n: r[0].lower() for n, r in rows.items()} != expected:
        raise SystemExit("Source-generated CRCs do not match all stock imports")
    (out / "providers.symvers").write_text("".join("\t".join(rows[n]) + "\n" for n in sorted(rows)))
    run(make + ["M=" + str(port), "KBUILD_EXTRA_SYMBOLS=" + str(out / "providers.symvers"), "modules"],
        out / "module-link.log")
    ko = port / "qcom_iommu_debug.ko"
    for tool in ("compare_arm64_function_branches", "compare_all_function_symbols",
                 "compare_module_runtime", "compare_module_metadata", "compare_module_versions"):
        run([sys.executable, ROOT / ("tools/" + tool + ".py"), "--stock", stock, "--candidate", ko],
            out / (tool + ".json"))
    runtime = json.loads((out / "compare_module_runtime.json").read_text())
    functions = json.loads((out / "compare_arm64_function_branches.json").read_text())
    metadata = json.loads((out / "compare_module_metadata.json").read_text())
    versions = json.loads((out / "compare_module_versions.json").read_text())
    if not (runtime["match"] and functions["raw_matches"] == functions["stock_functions"] == 36
            and all(x["match"] for x in metadata["metadata"].values())
            and not versions["imports"]["crc_differences"] and not versions["imports"]["stock_only"]
            and not versions["imports"]["candidate_only"]):
        raise SystemExit("Offline comparison did not match")
    report = dict(stock_sha256=sha(stock), candidate_sha256=sha(ko), matching_import_crcs=len(rows),
                  raw_function_matches=36, normalized_runtime_match=True, device_test=False, signed=False,
                  scope="Offline ELF comparison and direct source-generated CRCs only.")
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
