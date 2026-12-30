#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build the SSR initializer-order variant with source and provider checks."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

from build_qcom_sysmon_source_abi import dependencies, function_kcfi, versions

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-rproc-qcom-common-ssr-order"
OLD = ROOT / "references/nx809j-rproc-qcom-common-source-abi"
INPUTS = ROOT / "references/nx809j-qcom-sysmon-abi-rebuilt/inputs.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def logged(command, path):
    with path.open("w") as stream:
        subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock-dir", "built-smd", "built-smem",
                 "built-glink", "built-glink-smem",
                 "test-python", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    kernel, build, stock, out = (x.resolve() for x in
                                 (a.kernel_source, a.kernel_out, a.stock_dir, a.output))
    source = json.loads((REF / "sources.json").read_text())
    for key in ("base", "candidate"):
        if sha(ROOT / source[key + "_path"]) != source[key + "_sha256"]:
            raise SystemExit("Source hash mismatch: " + key)
    base = (ROOT / source["base_path"]).read_text()
    before = "\t\t.name = ssr->info->name,\n\t\t.crashed = false,"
    after = "\t\t.crashed = false,\n\t\t.name = ssr->info->name,"
    if base.count(before) != 3 or base.replace(before, after) != (ROOT / source["candidate_path"]).read_text():
        raise SystemExit("Unexpected initializer change")
    for entry in json.loads((OLD / "sources.json").read_text()):
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise SystemExit("Base input mismatch: " + entry["path"])
    manifest = json.loads((OLD / "kernel-providers.json").read_text())
    for entry in manifest:
        if sha(kernel / entry["kernel_path"]) != entry["sha256"]:
            raise SystemExit("Kernel source mismatch: " + entry["kernel_path"])
    inputs = json.loads(INPUTS.read_text())
    name = "rproc_qcom_common"
    if sha(stock / (name + ".ko")) != inputs["stock_sha256"][name]:
        raise SystemExit("Unexpected stock module")
    for provider, digest in inputs["diagnostic_provider_sha256"].items():
        if sha(stock / (provider + ".ko")) != digest:
            raise SystemExit("Unexpected stock provider: " + provider)
    built = {"qcom_smd": a.built_smd.resolve(), "smem": a.built_smem.resolve(),
             "qcom_glink": a.built_glink.resolve(), "qcom_glink_smem": a.built_glink_smem.resolve()}
    provider_reports = {
        "qcom_smd": ("qcom-smd-strict-upgrade-candidate.json", "offline_source_match"),
        "smem": ("smem-strict-upgrade-candidate.json", "offline_source_match"),
        "qcom_glink": ("qcom-glink-strict-attempt.json", "partial_diagnostic"),
        "qcom_glink_smem": ("qcom-glink-smem-source-review-candidate.json", "offline_match_with_partial_provider"),
    }
    provider_states = {}
    for provider, path in built.items():
        report, state = provider_reports[provider]
        proof = json.loads((ROOT / "validation" / report).read_text())
        if proof["state"] != state or sha(path) != proof["candidate_sha256"]:
            raise SystemExit("Unverified source-built provider: " + provider)
        provider_states[provider] = state
    out.mkdir()
    make = ["make", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
            "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
            "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES="]
    logged(make + ["-j1", *[e["build_target"] for e in manifest]], out / "kernel-build.log")
    kernel_versions = {}
    for entry in manifest:
        obj = build / entry["build_target"]
        cmd = obj.with_name("." + obj.name + ".cmd").read_text()
        generated = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", cmd, re.M))
        for symbol, crc in entry["symbols"].items():
            if generated.get(symbol) != crc:
                raise SystemExit("Kernel CRC mismatch: " + symbol)
            kernel_versions[symbol] = crc
    original = stock / (name + ".ko")
    imports = versions(original, "--show-modversions")
    exports = versions(original, "--show-exports")
    owners = inputs["module_imports"][name]
    symbols = {}
    for symbol, crc in imports.items():
        owner = owners.get(symbol, {}).get("owner", "vmlinux")
        if owner == "vmlinux":
            actual, kind = kernel_versions.get(symbol), "source_built_kernel"
        else:
            provider = built.get(owner, stock / (owner + ".ko"))
            actual = versions(provider, "--show-exports").get(symbol)
            kind = "source_built_module_export" if owner in built else "stock_provider"
        if actual != crc:
            raise SystemExit("Provider CRC mismatch: " + symbol)
        symbols[symbol] = dict(crc=crc, owner=owner, kind=kind)
        if owner in built:
            symbols[symbol].update(provider_sha256=sha(built[owner]),
                                   provider_report="validation/" + provider_reports[owner][0])
    symvers = out / "providers.symvers"
    symvers.write_text("".join(f"{v['crc']}\t{k}\t{v['owner']}\tEXPORT_SYMBOL\t\n"
                               for k, v in sorted(symbols.items())))
    module = out / name
    shutil.copytree(ROOT / "drivers" / name, module)
    shutil.copyfile(ROOT / source["candidate_path"], module / "qcom_common.c")
    flags = (f"-fmacro-prefix-map={module}=../soc-repo/drivers/remoteproc "
             f"-fdebug-prefix-map={module}=../soc-repo/drivers/remoteproc "
             f"-fdebug-prefix-map={build}=../nx809j-kernel-out "
             f"-I{module}/include -I{module} -I{kernel} -I{kernel}/drivers/remoteproc "
             f"-include {module}/include/linux/remoteproc/qcom_rproc.h "
             f"-include {module}/include/linux/rpmsg/qcom_glink.h "
             f"-include {module}/include/linux/rpmsg/qcom_smd.h "
             "-DCONFIG_RPROC_SSR_NOTIF_TIMEOUT=10000 -DCONFIG_QCOM_RPROC_COMMON=1 "
             "-DCONFIG_RPMSG_QCOM_GLINK=1 -DCONFIG_RPMSG_QCOM_GLINK_SMEM=1 -DCONFIG_RPMSG_QCOM_SMD=1")
    logged(make + ["M=" + str(module), "KCFLAGS=" + flags,
                   "KBUILD_EXTRA_SYMBOLS=" + str(symvers), "modules"], out / "module-build.log")
    candidate = module / (name + ".ko")
    if (versions(candidate, "--show-modversions") != imports
            or versions(candidate, "--show-exports") != exports
            or dependencies(candidate) != dependencies(original)):
        raise SystemExit("Module ABI mismatch")
    kcfi = function_kcfi(original, candidate, exports)
    for label, script, extra in (
        ("functions", "compare_ledtrig_functions.py", []),
        ("runtime", "compare_module_runtime.py", ["--codetag-lines", "--named-bss"]),
        ("metadata", "compare_module_metadata.py", []),
        ("versions", "compare_module_versions.py", []),
        ("emulation", "test_rproc_ssr_emulation.py", []),
    ):
        logged([str(a.test_python), str(ROOT / "tools" / script), "--stock", str(original),
                "--candidate", str(candidate), *extra], out / (label + ".json"))
    functions = json.loads((out / "functions.json").read_text())
    matches = sum(bool(v["stock"] and v["candidate"] and v["direct_external_branches_match"]
                       and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"])
                  for v in functions.values())
    metadata = json.loads((out / "metadata.json").read_text())["metadata"]
    if not all(row["match"] for row in metadata.values()):
        raise SystemExit("Module metadata mismatch")
    runtime = json.loads((out / "runtime.json").read_text())
    if matches != len(functions) or not runtime["object_normalized_match"]:
        raise SystemExit("Runtime comparison failed")
    counts = dict(Counter(v["kind"] for v in symbols.values()))
    write(out / "source-crcs.json", dict(symbols=symbols, provider_counts=counts))
    write(out / "report.json", dict(stock_sha256=sha(original), candidate_sha256=sha(candidate),
          state="offline_match_with_partial_provider", normalized_runtime_match=True,
          matching_raw_functions=matches, function_count=len(functions),
          matching_import_count=len(imports), matching_export_count=len(exports),
          import_versions_match=True, export_versions_match=True, dependencies_match=True,
          provider_counts=counts, module_provider_states=provider_states,
          kcfi=kcfi, device_test=False, installed=False,
          scope="Offline runtime match. GLINK provider retains a documented bounds correction and is partial."))
    print("Offline match", matches, "functions;", counts)


if __name__ == "__main__":
    main()
