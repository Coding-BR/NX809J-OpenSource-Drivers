#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build two version-correct q6_pdr_dlkm candidates using audited local providers."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-q6-pdr-dlkm-source-partial"
STOCK = "4eb88984f7b1c3a3c2fa8692891caf77241ce8c36e1e543efe3b6eb38e350cd9"
PDR_STOCK = "5f99634ce7e61613a87de622ead65ccc10bbcf705b0314b02e61a77015828af7"
CONFIG = "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"
PDR_SYMBOLS = {"pdr_add_lookup", "pdr_handle_alloc", "pdr_handle_release"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    result = subprocess.run(["modprobe", option, str(path)], text=True, capture_output=True, check=True)
    return {name: crc for crc, name in (line.split() for line in result.stdout.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "diagnostic", "provider", "stock", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    for name, value in vars(a).items():
        setattr(a, name, value.resolve())
    if a.output.exists() or any(c in str(a.output) for c in " ()"):
        p.error("Use a new output path without spaces or parentheses")
    report = json.loads((a.diagnostic / "report.json").read_text())
    provider_report = json.loads((a.provider / "report.json").read_text())
    provider = a.provider / "module/pdr_interface.ko"
    seed = a.diagnostic / "kernel-out"
    compiler = subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]
    if "12833971" not in compiler:
        p.error("Unexpected Clang build")
    if (sha(a.stock) != STOCK or sha(seed / ".config") != CONFIG
            or report["candidate_sha256"] != sha(a.diagnostic / "module/q6_pdr_dlkm.ko")
            or provider_report["stock_sha256"] != PDR_STOCK
            or provider_report["candidate_sha256"] != sha(provider)
            or report["stock_sha256"] != STOCK
            or report["matching_raw_functions"] != report["function_count"]
            or not report["normalized_runtime_match"] or not report["export_versions_match"]
            or report["module_provider_states"] != {"pdr_interface": "partial_diagnostic"}):
        p.error("Unexpected diagnostic or provider")
    sources = json.loads((REF / "sources.json").read_text())
    if any(sha(ROOT / x["path"]) != x["sha256"] for x in sources):
        p.error("Pinned source mismatch")
    header = a.kernel_source / "include/linux/soc/qcom/pdr.h"
    if sha(header) != "81566f9a172520aae215f4cadedb8cee538e3b0f152f88ae418449a1411765e2":
        p.error("Pinned PDR header mismatch")
    original = versions(a.stock, "--show-modversions")
    pdr_exports = versions(provider, "--show-exports")
    rows = [line.split("\t") for line in (a.provider / "module/Module.symvers").read_text().splitlines()]
    kernel_rows = [line.split("\t") for line in (a.diagnostic / "providers.symvers").read_text().splitlines()
                   if line.split()[1] not in PDR_SYMBOLS]
    if {row[1] for row in kernel_rows} != {"_printk", "module_layout"}:
        p.error("Unexpected kernel symbol set")
    combined = kernel_rows[:]
    for name in sorted(PDR_SYMBOLS):
        matches = [r for r in rows if r[1] == name]
        if (len(matches) != 1 or matches[0][0] != pdr_exports.get(name)
                or matches[0][0] != original.get(name) or matches[0][3] != "EXPORT_SYMBOL_GPL"
                or matches[0][4]):
            p.error("PDR export mismatch: " + name)
        combined.append([matches[0][0], name, "pdr_interface", matches[0][3], ""])
    if {r[1]: r[0] for r in combined} != original or len(combined) != len(original):
        p.error("Incomplete import coverage")
    a.output.mkdir(parents=True)
    symvers = a.output / "providers.symvers"
    symvers.write_text("".join("\t".join(r) + "\n" for r in combined))
    for label in ("a", "b"):
        out = a.output / label
        out.mkdir()
        kernel, module = out / "kernel-out", out / "module"
        shutil.copytree(seed, kernel, symlinks=True)
        module.mkdir()
        for entry in sources:
            dest = module / entry["target"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / entry["path"], dest)
        conf = kernel / ".config"
        text = conf.read_text()
        if text.count('CONFIG_LOCALVERSION="-4k"') != 1:
            p.error("Unexpected local version")
        conf.write_text(text.replace('CONFIG_LOCALVERSION="-4k"', 'CONFIG_LOCALVERSION="-maybe-dirty-4k"'))
        base = ["make", "-C", str(a.kernel_source), "O=" + str(kernel), "ARCH=arm64",
                "LLVM=1", "KBUILD_NOCMDDEP=1"]
        flags = (f"-fmacro-prefix-map={module}=../vendor/qcom/opensource/audio-kernel/dsp "
                 f"-fdebug-prefix-map={module}=../soc-repo/drivers/soc/qcom/zte "
                 f"-fdebug-prefix-map={kernel}=../nx809j-kernel-out "
                 f"-DCONFIG_MSM_QDSP6_PDR=1 -I{module}")
        for stage, options in (("sync", ["syncconfig"]), ("prepare", ["prepare"]),
                               ("module", ["KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
                                           "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=",
                                           "M=" + str(module), "KCFLAGS=" + flags,
                                           "KBUILD_EXTRA_SYMBOLS=" + str(symvers), "modules"])):
            with (out / (stage + ".log")).open("w") as log:
                subprocess.run(base + options, stdout=log, stderr=subprocess.STDOUT, check=True)
        candidate = module / "q6_pdr_dlkm.ko"
        commands = (("functions.json", "compare_ledtrig_functions.py", []),
                    ("runtime.json", "compare_module_runtime.py", ["--codetag-lines", "--named-bss"]),
                    ("kcfi.json", "check_zte_misc_kcfi.py",
                     ["--symbol", "audio_pdr_service_register", "--symbol", "audio_pdr_service_deregister"]))
        for filename, tool, options in commands:
            with (out / filename).open("w") as stream:
                subprocess.run([sys.executable, str(ROOT / "tools" / tool), "--stock", str(a.stock),
                                "--candidate", str(candidate), *options], stdout=stream, check=True)
        funcs = json.loads((out / "functions.json").read_text())
        runtime = json.loads((out / "runtime.json").read_text())
        kcfi = json.loads((out / "kcfi.json").read_text())
        matches = sum(bool(v["stock"] and v["candidate"] and v["direct_external_branches_match"]
                           and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"])
                      for v in funcs.values())
        imports_match = versions(candidate, "--show-modversions") == original
        exports_match = versions(candidate, "--show-exports") == versions(a.stock, "--show-exports")
        def dependencies(path):
            return subprocess.check_output(["modinfo", "-F", "depends", str(path)], text=True).strip()
        result = dict(state="partial_diagnostic", stock_sha256=STOCK, candidate_sha256=sha(candidate),
                      matching_raw_functions=matches, function_count=len(funcs),
                      normalized_runtime_match=runtime["object_normalized_match"],
                      export_versions_match=exports_match, import_versions_match=imports_match,
                      dependencies_match=dependencies(candidate) == dependencies(a.stock),
                      kcfi=kcfi, provider_counts=report["provider_counts"],
                      module_provider_states=report["module_provider_states"],
                      localversion="-maybe-dirty-4k", device_test=False)
        (out / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        if not imports_match or not exports_match:
            p.error("Candidate version mismatch")
    subprocess.run([sys.executable, str(ROOT / "tools/audit_q6_pdr_source.py"),
                    "--stock", str(a.stock), "--first", str(a.output / "a"),
                    "--second", str(a.output / "b")], check=True)


if __name__ == "__main__":
    main()
