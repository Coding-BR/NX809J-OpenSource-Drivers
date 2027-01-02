#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Rebuild the audio notifier twice with source-generated provider CRCs."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-q6-notifier-source-partial"
STOCK = "2b85c1c3bc79cf06fb0a891dedc614607c5a6b9e4c452a6c452f2bf3503f68fc"
CONFIG = "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"
PROVIDER_STOCK = {
    "q6_pdr_dlkm": "4eb88984f7b1c3a3c2fa8692891caf77241ce8c36e1e543efe3b6eb38e350cd9",
    "rproc_qcom_common": "81284f669a26acc0ea1c9e931a5f6761760bf70e11774b21f00e6bc90a139686",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    text = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {n: c for c, n in (line.split() for line in text.splitlines())}


def field(path, name):
    return sorted(subprocess.check_output(["modinfo", "-F", name, str(path)], text=True).splitlines())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "diagnostic", "pdr-provider", "rproc-provider", "stock", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    for key, value in vars(a).items():
        setattr(a, key, value.resolve())
    if a.output.exists() or any(c in str(a.output) for c in " ()"):
        p.error("Use a new output path without spaces or parentheses")
    if "12833971" not in subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]:
        p.error("Unexpected Clang")
    diagnostic = json.loads((a.diagnostic / "report.json").read_text())
    seed = a.diagnostic / "kernel-out"
    if (sha(a.stock) != STOCK or sha(seed / ".config") != CONFIG
            or diagnostic["candidate_sha256"] != sha(a.diagnostic / "module/q6_notifier_dlkm.ko")
            or diagnostic["stock_sha256"] != STOCK or not diagnostic["normalized_runtime_match"]
            or diagnostic["matching_raw_functions"] != diagnostic["function_count"]
            or diagnostic["function_count"] != 14):
        p.error("Unexpected diagnostic")
    config = json.loads((REF / "diagnostic.json").read_text())
    sources = json.loads((REF / "sources.json").read_text())
    if any(sha(ROOT / s["path"]) != s["sha256"] for s in sources):
        p.error("Pinned source mismatch")
    if any(sha(ROOT / s["path"]) != s["sha256"] for s in config.get("evidence", [])):
        p.error("Pinned evidence mismatch")
    providers = {"q6_pdr_dlkm": a.pdr_provider, "rproc_qcom_common": a.rproc_provider}
    original = versions(a.stock, "--show-modversions")
    kernel_rows = [line.split("\t") for line in (a.diagnostic / "providers.symvers").read_text().splitlines()
                   if line.split("\t")[1] not in config["provider_symbols"]]
    combined = kernel_rows[:]
    for name, directory in providers.items():
        report = json.loads((directory / "report.json").read_text())
        module = directory / "module" / (name + ".ko")
        if (report["stock_sha256"] != PROVIDER_STOCK[name] or report["candidate_sha256"] != sha(module)
                or report["state"] != "partial_diagnostic" or not report["normalized_runtime_match"]):
            p.error("Unexpected source provider: " + name)
        exports = versions(module, "--show-exports")
        rows = [line.split("\t") for line in (directory / "module/Module.symvers").read_text().splitlines()]
        for symbol, owner in config["provider_symbols"].items():
            if owner != name:
                continue
            found = [r for r in rows if r[1] == symbol]
            if (len(found) != 1 or found[0][0] != exports.get(symbol)
                    or exports.get(symbol) != original.get(symbol) or found[0][4]
                    or found[0][3] not in ("EXPORT_SYMBOL", "EXPORT_SYMBOL_GPL")):
                p.error("Provider CRC mismatch: " + symbol)
            combined.append([found[0][0], symbol, name, found[0][3], ""])
    if {r[1]: r[0] for r in combined} != original or len(combined) != len(original):
        p.error("Incomplete import coverage")
    a.output.mkdir(parents=True)
    symvers = a.output / "providers.symvers"
    symvers.write_text("".join("\t".join(r) + "\n" for r in combined))
    hashes = []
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
        flags = (f"-fmacro-prefix-map={module}={config['macro_prefix']} "
                 f"-fdebug-prefix-map={module}=../soc-repo/drivers/soc/qcom/zte "
                 f"-fdebug-prefix-map={kernel}=../nx809j-kernel-out")
        for define in config["config_defines"]:
            flags += " -D" + define
        for inc in config["module_include_dirs"]:
            flags += " -I" + str(module / inc)
        base = ["make", "-C", str(a.kernel_source), "O=" + str(kernel), "ARCH=arm64", "LLVM=1", "KBUILD_NOCMDDEP=1"]
        for stage, options in (("sync", ["syncconfig"]), ("prepare", ["prepare"]),
                               ("module", ["KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
                                           "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=",
                                           "M=" + str(module), "KCFLAGS=" + flags,
                                           "KBUILD_EXTRA_SYMBOLS=" + str(symvers), "modules"])):
            with (out / (stage + ".log")).open("w") as log:
                subprocess.run(base + options, stdout=log, stderr=subprocess.STDOUT, check=True)
        candidate = module / "q6_notifier_dlkm.ko"
        hashes.append(sha(candidate))
        tests = (("functions.json", "compare_ledtrig_functions.py", []),
                 ("runtime.json", "compare_module_runtime.py", ["--codetag-lines", "--named-bss",
                   "--symbol-map", str(ROOT / config["symbol_map"])]),
                 ("kcfi.json", "check_zte_misc_kcfi.py",
                  [arg for name in config["kcfi_symbols"] for arg in ("--symbol", name)]))
        for filename, tool, options in tests:
            with (out / filename).open("w") as log:
                subprocess.run([sys.executable, str(ROOT / "tools" / tool), "--stock", str(a.stock),
                                "--candidate", str(candidate), *options], stdout=log, check=True)
        functions = json.loads((out / "functions.json").read_text())
        matches = sum(bool(v["stock"] and v["candidate"] and v["direct_external_branches_match"]
                           and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"])
                      for v in functions.values())
        runtime = json.loads((out / "runtime.json").read_text())
        if (matches != 14 or len(functions) != 14 or not runtime["object_normalized_match"]
                or versions(candidate, "--show-modversions") != original
                or versions(candidate, "--show-exports") != versions(a.stock, "--show-exports")
                or any(field(candidate, key) != field(a.stock, key) for key in
                       ("vermagic", "license", "depends", "alias", "firmware", "parm", "softdep"))):
            p.error("Candidate comparison failed")
    if hashes[0] != hashes[1]:
        p.error("Independent ELF builds differ")
    result = dict(state="offline_match_with_partial_provider", stock_sha256=STOCK,
                  candidate_sha256=hashes[0], build_sha256=hashes, identical_elf=True,
                  matching_raw_functions=14, function_count=14, normalized_runtime_match=True,
                  versions_match=True, exports_match=True, kcfi_exports_match=5,
                  provider_counts=diagnostic["provider_counts"],
                  module_provider_states=diagnostic["module_provider_states"],
                  localversion="-maybe-dirty-4k", device_test=False)
    (a.output / "audit.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
