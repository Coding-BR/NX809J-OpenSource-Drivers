#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build the sysmon, QMI and remoteproc candidates without a device."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-qcom-sysmon-abi-rebuilt"
MODULES = ("qmi_helpers", "rproc_qcom_common", "qcom_sysmon")
SOURCES = {"qmi_helpers": "qmi-helpers", "rproc_qcom_common": "rproc_qcom_common",
           "qcom_sysmon": "qcom_sysmon"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, flag):
    result = subprocess.check_output(["modprobe", flag, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in result.splitlines())}


def logged(command, log):
    with log.open("w") as stream:
        result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT)
    if result.returncode:
        raise SystemExit("Build or check failed. See " + str(log))


def function_kcfi(stock, candidate, names):
    from elftools.elf.elffile import ELFFile
    from check_zte_misc_kcfi import prefixes

    with stock.open("rb") as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name(".symtab")
        functions = []
        for name in names:
            matches = symbols.get_symbol_by_name(name) or []
            if len(matches) != 1:
                raise SystemExit("Ambiguous exported symbol: " + name)
            if matches[0]["st_info"]["type"] == "STT_FUNC":
                functions.append(name)
    old, new = prefixes(stock, functions), prefixes(candidate, functions)
    if old != new:
        raise SystemExit("Export KCFI mismatch: " + str(candidate))
    return {"function_exports": len(functions), "prefixes": old, "match": True}


def dependencies(path):
    value = subprocess.check_output(["modinfo", "-F", "depends", str(path)], text=True).strip()
    return set(filter(None, value.split(",")))


def candidate_reports(report, out):
    for name, proof in report["modules"].items():
        counts = Counter({"source_built_kernel": proof["kernel_source_imports"]})
        if proof["source_provider_imports"]:
            counts["source_built_module_export"] = len(proof["source_provider_imports"])
        if proof["diagnostic_provider_imports"]:
            counts["stock_provider"] = len(proof["diagnostic_provider_imports"])
        states = {item["owner"]: ("partial_diagnostic" if item["owner"] == "rproc_qcom_common"
                                  else "offline_match_source_crc")
                  for item in proof["source_provider_imports"].values()}
        summary = {**proof, "normalized_runtime_match": proof["normalized_runtime_match"],
                   "provider_counts": dict(counts), "module_provider_states": states,
                   "state": "partial_offline" if not proof["normalized_runtime_match"] else "offline_match",
                   "device_test": False, "detail_report": "validation/source-abi/qcom-sysmon/report.json"}
        (out / (name + "-candidate.json")).write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock-dir", "test-python", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    kernel, stock, out = args.kernel_source.resolve(), args.stock_dir.resolve(), args.output.resolve()
    inputs = json.loads((REF / "inputs.json").read_text())
    manifest = json.loads((REF / "kernel-providers.json").read_text())
    for entry in manifest:
        if sha(kernel / entry["kernel_path"]) != entry["sha256"]:
            raise SystemExit("Kernel source hash mismatch: " + entry["kernel_path"])
    for entry in json.loads((REF / "sources.json").read_text()):
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise SystemExit("Candidate source hash mismatch: " + entry["path"])
    for name, digest in {**inputs["stock_sha256"], **inputs["diagnostic_provider_sha256"]}.items():
        if sha(stock / (name + ".ko")) != digest:
            raise SystemExit("Stock artifact hash mismatch: " + name)

    out.mkdir()
    build = out / "kernel-out"
    shutil.copytree(args.kernel_out, build, symlinks=True)
    make = ["make", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
            "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
            "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES="]
    logged(make + ["-j1", *[e["build_target"] for e in manifest]], out / "kernel-build.log")
    kernel_versions = {}
    for entry in manifest:
        obj = build / entry["build_target"]
        command = obj.with_name("." + obj.name + ".cmd").read_text()
        generated = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", command, re.M))
        for name, crc in entry["symbols"].items():
            if generated.get(name) != crc:
                raise SystemExit("Kernel CRC mismatch: " + name + " in " + entry["build_target"])
            kernel_versions[name] = crc

    built, proofs = {}, {}
    for name in MODULES:
        original = stock / (name + ".ko")
        imports = versions(original, "--show-modversions")
        expected_exports = versions(original, "--show-exports")
        available, source_imports, diagnostic_imports = {}, {}, {}
        for symbol, crc in imports.items():
            owner = inputs["module_imports"][name].get(symbol)
            if owner:
                provider = owner["owner"]
                if owner["crc"] != crc:
                    raise SystemExit("Recorded module CRC mismatch: " + symbol)
                if provider in built:
                    actual = built[provider]["exports"].get(symbol)
                    source_imports[symbol] = {"owner": provider, "crc": actual}
                else:
                    actual = versions(stock / (provider + ".ko"), "--show-exports").get(symbol)
                    diagnostic_imports[symbol] = {"owner": provider, "crc": actual}
            else:
                actual = kernel_versions.get(symbol)
            if actual != crc:
                raise SystemExit("Import CRC mismatch: " + name + ": " + symbol)
            owner_name = owner["owner"] if owner else "vmlinux"
            available[symbol] = (crc, owner_name)
        symvers = out / (name + ".symvers")
        symvers.write_text("".join(f"{crc}\t{symbol}\t{owner}\tEXPORT_SYMBOL\t\n"
                                  for symbol, (crc, owner) in sorted(available.items())))
        dest = out / name
        shutil.copytree(ROOT / "drivers" / SOURCES[name], dest)
        prefix = "../soc-repo/drivers/soc/qcom" if name == "qmi_helpers" else "../soc-repo/drivers/remoteproc"
        flags = (f"-fmacro-prefix-map={dest}={prefix} "
                 f"-fdebug-prefix-map={dest}={prefix} "
                 f"-fdebug-prefix-map={build}=../nx809j-kernel-out")
        if name == "rproc_qcom_common":
            flags += (f" -I{dest}/include -I{dest} -I{kernel} -I{kernel}/drivers/remoteproc"
                      f" -include {dest}/include/linux/remoteproc/qcom_rproc.h"
                      f" -include {dest}/include/linux/rpmsg/qcom_glink.h"
                      f" -include {dest}/include/linux/rpmsg/qcom_smd.h"
                      " -DCONFIG_RPROC_SSR_NOTIF_TIMEOUT=10000 -DCONFIG_QCOM_RPROC_COMMON=1"
                      " -DCONFIG_RPMSG_QCOM_GLINK=1 -DCONFIG_RPMSG_QCOM_GLINK_SMEM=1"
                      " -DCONFIG_RPMSG_QCOM_SMD=1")
        if name == "qcom_sysmon":
            flags += (f" -include {ROOT}/drivers/qmi-helpers/qmi-target.h"
                      " -DCONFIG_QCOM_SYSMON=1 -DCONFIG_RPROC_SYSMON_NOTIF_TIMEOUT=10000"
                      " -DCONFIG_RPROC_SYSMON_SHUTDOWN_NOTIF_TIMEOUT=10000")
        logged(make + ["M=" + str(dest), "KCFLAGS=" + flags,
                       "KBUILD_EXTRA_SYMBOLS=" + str(symvers), "modules"], out / (name + "-build.log"))
        candidate = dest / (name + ".ko")
        actual_exports = versions(candidate, "--show-exports")
        if actual_exports != expected_exports or versions(candidate, "--show-modversions") != imports:
            raise SystemExit("Built module version mismatch: " + name)
        if dependencies(candidate) != dependencies(original):
            raise SystemExit("Built module dependency mismatch: " + name)
        kcfi = function_kcfi(original, candidate, actual_exports)
        built[name] = {"exports": actual_exports}
        for label, script, extra in (
            ("functions", "compare_ledtrig_functions.py", []),
            ("runtime", "compare_module_runtime.py", ["--codetag-lines", "--named-bss"]),
        ):
            with (out / (name + "-" + label + ".json")).open("w") as stream:
                subprocess.run([str(args.test_python), str(ROOT / "tools" / script),
                                "--stock", str(original), "--candidate", str(candidate), *extra],
                               stdout=stream, check=True)
        functions = json.loads((out / (name + "-functions.json")).read_text())
        runtime = json.loads((out / (name + "-runtime.json")).read_text())
        matches = sum(bool(v["stock"] and v["candidate"] and v["direct_external_branches_match"]
                           and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"])
                      for v in functions.values())
        normalized = sum(bool(v["stock"] and v["candidate"] and v["direct_external_branches_match"]
                              and v["stock"]["normalized_internal_calls_sha256"]
                              == v["candidate"]["normalized_internal_calls_sha256"])
                         for v in functions.values())
        proofs[name] = {"stock_sha256": sha(original), "candidate_sha256": sha(candidate),
                        "kernel_source_imports": len(imports) - len(source_imports) - len(diagnostic_imports),
                        "source_provider_imports": source_imports, "diagnostic_provider_imports": diagnostic_imports,
                        "import_count": len(imports), "export_count": len(actual_exports),
                        "import_versions_match": True, "export_versions_match": True,
                        "dependencies_match": True, "kcfi": kcfi,
                        "matching_raw_functions": matches, "function_count": len(functions),
                        "matching_normalized_functions": normalized,
                        "normalized_runtime_match": runtime["object_normalized_match"]}
    candidate = out / "qcom_sysmon/qcom_sysmon.ko"
    symbols = versions(stock / "qcom_sysmon.ko", "--show-exports")
    kcfi = [str(args.test_python), str(ROOT / "tools/check_zte_misc_kcfi.py"),
            "--stock", str(stock / "qcom_sysmon.ko"), "--candidate", str(candidate)]
    for symbol in sorted(symbols):
        kcfi += ["--symbol", symbol]
    logged(kcfi, out / "qcom_sysmon-kcfi.json")
    subprocess.run([str(args.test_python), str(ROOT / "tools/test_qcom_sysmon.py")], check=True)
    for module, script, label in (
        ("qmi_helpers", "test_qmi_helpers_emulation.py", "qmi-emulation"),
        ("rproc_qcom_common", "test_rproc_ssr_emulation.py", "rproc-ssr-emulation"),
    ):
        logged([str(args.test_python), str(ROOT / "tools" / script),
                "--stock", str(stock / (module + ".ko")),
                "--candidate", str(out / module / (module + ".ko"))], out / (label + ".json"))
        result = json.loads((out / (label + ".json")).read_text())
        proofs[module]["emulation_cases"] = result["case_count"]
        proofs[module]["emulation_match"] = result["match"]
    report = {"state": "partial_offline", "device_test": False, "modules": proofs,
              "scope": "Kernel CRCs and QMI/remoteproc exports generated from source. "
                       "Remoteproc own imports from four external modules still use stock diagnostic metadata."}
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    candidate_reports(report, out)
    print(json.dumps({n: {k: v for k, v in p.items()
                          if k in ("import_count", "export_count", "matching_raw_functions", "function_count",
                                   "normalized_runtime_match")} for n, p in proofs.items()}, indent=2))


if __name__ == "__main__":
    main()
