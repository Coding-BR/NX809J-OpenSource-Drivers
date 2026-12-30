#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare sysmon using the source-built QMI and remoteproc provider chain."""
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
REF = ROOT / "references/nx809j-qcom-sysmon-source-abi"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def logged(command, path):
    with path.open("w") as stream:
        subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock", "qmi", "rproc", "test-python", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    a = parser.parse_args()
    kernel, build, stock, out = (p.resolve() for p in
                                 (a.kernel_source, a.kernel_out, a.stock, a.output))
    config = json.loads((REF / "diagnostic.json").read_text())
    if sha(stock) != config["stock_sha256"]:
        raise SystemExit("Unexpected stock module")
    for entry in json.loads((REF / "sources.json").read_text()):
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise SystemExit("Source mismatch: " + entry["path"])
    if sha(ROOT / "drivers/qmi-helpers/qmi-target.h") != "04da25600622dd5a760cf130eb04a1361e18ada2c0de65ed98a288e5bc367033":
        raise SystemExit("QMI header mismatch")
    manifest = json.loads((REF / "kernel-providers.json").read_text())
    for entry in manifest:
        if sha(kernel / entry["kernel_path"]) != entry["sha256"]:
            raise SystemExit("Kernel source mismatch: " + entry["kernel_path"])
    paths = {"qmi_helpers": a.qmi, "rproc_qcom_common": a.rproc}
    reports = {"qmi_helpers": "qmi-helpers-strict-upgrade-candidate.json",
               "rproc_qcom_common": "rproc-qcom-common-ssr-order-candidate.json"}
    states, exports = {}, {}
    for name, path in paths.items():
        proof = json.loads((ROOT / "validation" / reports[name]).read_text())
        if sha(path) != proof["candidate_sha256"]:
            raise SystemExit("Unverified source-built provider: " + name)
        states[name] = proof["state"]
        exports[name] = versions(path, "--show-exports")
    out.mkdir()
    make = ["make", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
            "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
            "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES="]
    logged(make + ["-j1", *[e["build_target"] for e in manifest]], out / "kernel-build.log")
    kernel_crcs = {}
    for entry in manifest:
        obj = build / entry["build_target"]
        cmd = obj.with_name("." + obj.name + ".cmd").read_text()
        generated = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", cmd, re.M))
        for name, crc in entry["symbols"].items():
            if generated.get(name) != crc:
                raise SystemExit("Kernel CRC mismatch: " + name)
            kernel_crcs[name] = crc
    imports = versions(stock, "--show-modversions")
    symbols = {}
    for symbol, crc in imports.items():
        owner = config["provider_symbols"].get(symbol, "vmlinux")
        actual = kernel_crcs.get(symbol) if owner == "vmlinux" else exports[owner].get(symbol)
        if actual != crc:
            raise SystemExit("Provider CRC mismatch: " + symbol)
        symbols[symbol] = dict(crc=crc, owner=owner, kind=(
            "source_built_kernel" if owner == "vmlinux" else "source_built_module_export"))
        if owner in paths:
            symbols[symbol].update(provider_sha256=sha(paths[owner]),
                                   provider_report="validation/" + reports[owner])
    symvers = out / "providers.symvers"
    symvers.write_text("".join(f"{v['crc']}\t{k}\t{v['owner']}\tEXPORT_SYMBOL\t\n"
                               for k, v in sorted(symbols.items())))
    module = out / "module"
    shutil.copytree(ROOT / "drivers/qcom_sysmon", module)
    flags = (f"-fmacro-prefix-map={module}=../soc-repo/drivers/remoteproc "
             f"-fdebug-prefix-map={module}=../soc-repo/drivers/remoteproc "
             f"-fdebug-prefix-map={build}=../nx809j-kernel-out "
             f"-include {ROOT}/drivers/qmi-helpers/qmi-target.h "
             "-DCONFIG_QCOM_SYSMON=1 -DCONFIG_RPROC_SYSMON_NOTIF_TIMEOUT=10000 "
             "-DCONFIG_RPROC_SYSMON_SHUTDOWN_NOTIF_TIMEOUT=10000")
    logged(make + ["M=" + str(module), "KCFLAGS=" + flags,
                   "KBUILD_EXTRA_SYMBOLS=" + str(symvers), "modules"], out / "module-build.log")
    candidate = module / "qcom_sysmon.ko"
    if (versions(candidate, "--show-modversions") != imports
            or versions(candidate, "--show-exports") != versions(stock, "--show-exports")
            or dependencies(candidate) != dependencies(stock)):
        raise SystemExit("Module ABI mismatch")
    kcfi = function_kcfi(stock, candidate, versions(stock, "--show-exports"))
    for label, script, extra in (
        ("functions", "compare_ledtrig_functions.py", []),
        ("runtime", "compare_module_runtime.py", ["--codetag-lines", "--named-bss"]),
        ("metadata", "compare_module_metadata.py", []),
        ("versions", "compare_module_versions.py", []),
    ):
        logged([str(a.test_python), str(ROOT / "tools" / script), "--stock", str(stock),
                "--candidate", str(candidate), *extra], out / (label + ".json"))
    functions = json.loads((out / "functions.json").read_text())
    matches = sum(bool(v["stock"] and v["candidate"] and v["direct_external_branches_match"]
                       and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"])
                  for v in functions.values())
    runtime = json.loads((out / "runtime.json").read_text())["object_normalized_match"]
    metadata = json.loads((out / "metadata.json").read_text())["metadata"]
    if not runtime or matches != len(functions) or not all(v["match"] for v in metadata.values()):
        raise SystemExit("Runtime or metadata mismatch")
    counts = dict(Counter(v["kind"] for v in symbols.values()))
    write(out / "source-crcs.json", dict(symbols=symbols, provider_counts=counts))
    write(out / "report.json", dict(stock_sha256=sha(stock), candidate_sha256=sha(candidate),
          state="offline_match_with_partial_provider", normalized_runtime_match=runtime,
          matching_raw_functions=matches, function_count=len(functions),
          matching_import_count=len(imports), matching_export_count=len(versions(stock, "--show-exports")),
          import_versions_match=True, export_versions_match=True, dependencies_match=True,
          provider_counts=counts, module_provider_states=states, kcfi=kcfi,
          device_test=False, installed=False,
          scope="Remoteproc uses source-built GLINK providers. Main GLINK remains partial."))
    print("Offline match", matches, "functions;", counts)


if __name__ == "__main__":
    main()
