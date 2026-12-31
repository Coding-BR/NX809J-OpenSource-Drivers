#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build and review qcom-dload-mode offline using source-derived direct CRCs."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PORT = ROOT / "drivers/qcom-dload-mode"
PLAN = ROOT / "references/nx809j-qcom-dload-mode"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(cmd, log):
    with log.open("w") as stream:
        subprocess.run([str(x) for x in cmd], stdout=stream, stderr=subprocess.STDOUT, check=True)


def versions(path):
    text = subprocess.check_output(["modprobe", "--show-modversions", str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in text.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "stock", "scm-module", "minidump-module", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    kernel, build, stock, out = (getattr(a, n).resolve()
                                for n in ("kernel", "kernel_out", "stock", "output"))
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output path without spaces or parentheses")
    plan = json.loads((PLAN / "sources.json").read_text())
    for entry in plan["files"]:
        if sha(ROOT / entry["path"]) != entry["local_sha256"]:
            raise SystemExit("Source hash mismatch: " + entry["path"])
    for entry in plan["provider_local_files"]:
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise SystemExit("Provider source hash mismatch: " + entry["path"])
    if sha(stock) != plan["stock_sha256"]:
        raise SystemExit("Stock hash mismatch")
    for module, report in zip((a.scm_module, a.minidump_module), plan["provider_reports"]):
        if sha(module) != json.loads((ROOT / report).read_text())["candidate_sha256"]:
            raise SystemExit("Provider hash mismatch: " + str(module))

    out.mkdir(parents=True)
    module = out / "candidate"
    shutil.copytree(PORT, module)
    make = ["make", "-j8", "-C", kernel, "O=" + str(build), "ARCH=arm64", "LLVM=1",
            "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
            "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES="]
    run(make + ["M=" + str(module), "qcom-dload-mode.o"], out / "candidate-build.log")
    obj = module / "qcom-dload-mode.o"
    run([sys.executable, ROOT / "tools/collect_kernel_import_crc.py", kernel, build, obj, stock,
         out / "kernel-crcs.json", "--build", "--build-log", out / "kernel-crc-build.log"],
        out / "kernel-crc-review.log")
    run(make + ["kernel/module/version.o"], out / "layout-build.log")
    run([sys.executable, ROOT / "tools/build_source_kernel_symvers.py", "--kernel", kernel,
         "--build", build, "--report", out / "kernel-crcs.json", "--extra", PLAN / "kernel-extra.json",
         "--stock", stock, "--output", out / "kernel.symvers"], out / "kernel-symvers.log")

    wdt, km = out / "wdt", out / "kmparam"
    inc = wdt / "include/soc/qcom"
    inc.mkdir(parents=True)
    km.mkdir()
    wdt_plan = json.loads((ROOT / "references/nx809j-watchdog/qcom_soc_wdt.json").read_text())
    header = next(e for e in wdt_plan["sources"] if e["path"].endswith("watchdog.h"))
    if sha(ROOT / header["local_path"]) != header["sha256"]:
        raise SystemExit("Watchdog header hash mismatch")
    text = (ROOT / header["local_path"]).read_text()
    for patch in wdt_plan["patches"]:
        if patch["path"].endswith("watchdog.h"):
            if text.count(patch["before"]) != 1:
                raise SystemExit("Watchdog header patch mismatch")
            text = text.replace(patch["before"], patch["after"])
    (inc / "watchdog.h").write_text(text)
    shutil.copyfile(PORT / "include/soc/qcom/minidump.h", inc / "minidump.h")
    shutil.copyfile(ROOT / "candidates/partial/qcom_wdt_core/qcom_wdt_core.c", wdt / "qcom_wdt_core.c")
    shutil.copyfile(ROOT / "drivers/kmparam/kmparam.c", km / "kmparam.c")
    (wdt / "Kbuild").write_text("obj-m += qcom_wdt_core.o\nccflags-y += -I$(src)/include -DCONFIG_QCOM_WDT_CORE=1\n")
    (km / "Kbuild").write_text("obj-m += kmparam.o\n")
    flags = ("-DCONFIG_QCOM_WATCHDOG_BARK_TIME=11000 -DCONFIG_QCOM_WATCHDOG_PET_TIME=9360 "
             "-DCONFIG_QCOM_WATCHDOG_IPI_PING=1 -DCONFIG_QCOM_WATCHDOG_WAKEUP_ENABLE=1 "
             "-DCONFIG_QCOM_MINIDUMP_PANIC_DUMP=1 -DCONFIG_QCOM_FORCE_WDOG_BITE_ON_PANIC=1 "
             "-DCONFIG_QCOM_MINIDUMP=1")
    for directory, name in ((wdt, "qcom_wdt_core"), (km, "kmparam")):
        run(make + ["M=" + str(directory), "KCFLAGS=" + flags, name + ".o"], out / (name + "-build.log"))
        (directory / (name + ".mod")).write_text(str(directory / (name + ".o")) + "\n")
    run([build / "scripts/mod/modpost", "-M", "-m", "-w", "-o", out / "local.symvers",
         wdt / "qcom_wdt_core.o", km / "kmparam.o"], out / "provider-modpost.log")
    run([sys.executable, ROOT / "tools/assemble_qcom_dload_symvers.py",
         "--stock", stock, "--candidate", obj, "--kernel-symvers", out / "kernel.symvers",
         "--local-symvers", out / "local.symvers", "--scm-module", a.scm_module,
         "--minidump-module", a.minidump_module, "--output", out / "providers.symvers",
         "--evidence", out / "providers.json"], out / "provider-review.log")
    run(make + ["M=" + str(module), "KBUILD_EXTRA_SYMBOLS=" + str(out / "providers.symvers"), "modules"],
        out / "module-link.log")
    ko = module / "qcom-dload-mode.ko"
    for tool, label in (("compare_arm64_function_branches.py", "branches"),
                        ("compare_all_function_symbols.py", "functions"),
                        ("compare_module_runtime.py", "runtime"),
                        ("compare_module_metadata.py", "metadata")):
        command = [sys.executable, ROOT / "tools" / tool, "--stock", stock, "--candidate", ko]
        with (out / (label + ".json")).open("w") as stream, (out / (label + ".log")).open("w") as log:
            result = subprocess.run([str(x) for x in command], stdout=stream, stderr=log)
        if result.returncode not in ((0, 1) if label == "functions" else (0,)):
            raise SystemExit("Comparison failed: " + label)
    run([sys.executable, ROOT / "tools/audit_arm64_function_differences.py", "--merge-constants",
         "--stock", stock, "--candidate", ko], out / "relocation-audit.json")
    expected, actual = versions(stock), versions(ko)
    if expected != actual:
        raise SystemExit("Linked import CRCs differ")
    report = {"stock_sha256": sha(stock), "candidate_sha256": sha(ko),
              "matching_import_crcs": len(actual), "device_test": False,
              "state": "partial_offline", "scope": "Direct source CRCs and offline ELF comparisons. "
              "Provider behavior and device acceptance remain unverified."}
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
