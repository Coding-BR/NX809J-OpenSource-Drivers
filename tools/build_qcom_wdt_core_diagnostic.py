#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile the adapted watchdog core as an offline, stock-CRC diagnostic."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import re

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, flag):
    lines = subprocess.check_output(["modprobe", flag, str(path)], text=True)
    return {name: crc for crc, name in (line.split()[:2] for line in lines.splitlines())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock-dir", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--provider-module", action="append", type=Path, default=[],
                        help="Previously built candidate provider; may be repeated")
    a = parser.parse_args()
    a.output = a.output.resolve()
    source_entries = json.loads((ROOT / "references/nx809j-watchdog/reviewed/sources.json").read_text())
    soc_manifest = json.loads((ROOT / "references/nx809j-watchdog/qcom_soc_wdt.json").read_text())
    for entry in source_entries:
        if sha(ROOT / entry["local_path"]) != entry["sha256"]:
            raise SystemExit("Donor hash mismatch")
    adapted = source_entries[0]["adapted_source"]
    if sha(ROOT / adapted["local_path"]) != adapted["sha256"]:
        raise SystemExit("Adapted source hash mismatch")
    for entry in source_entries[0]["kernel_evidence"]:
        if sha(a.kernel_source / entry["path"]) != entry["sha256"]:
            raise SystemExit("Kernel evidence hash mismatch: " + entry["path"])
    stock = a.stock_dir / "qcom_wdt_core.ko"
    if sha(stock) != soc_manifest["stock_provider"]["sha256"]:
        raise SystemExit("Stock core hash mismatch")
    a.output.mkdir()
    out = a.output / "kernel-out"
    shutil.copytree(a.kernel_out, out, symlinks=True)
    module = a.output / "module"
    module.mkdir()
    shutil.copyfile(ROOT / adapted["local_path"], module / "qcom_wdt_core.c")
    inc = module / "include/soc/qcom"
    inc.mkdir(parents=True)
    header = next(e for e in soc_manifest["sources"] if e["path"].endswith("watchdog.h"))
    if sha(ROOT / header["local_path"]) != header["sha256"]:
        raise SystemExit("Header hash mismatch")
    shutil.copyfile(ROOT / header["local_path"], inc / "watchdog.h")
    for patch_item in soc_manifest["patches"]:
        if not patch_item["path"].endswith("watchdog.h"):
            continue
        path = inc / "watchdog.h"
        text = path.read_text()
        if text.count(patch_item["before"]) != 1:
            raise SystemExit("Header patch mismatch")
        path.write_text(text.replace(patch_item["before"], patch_item["after"]))
    shutil.copyfile(ROOT / source_entries[1]["local_path"], inc / "minidump.h")
    (module / "Makefile").write_text(
        "obj-m += qcom_wdt_core.o\nccflags-y += -I$(src)/include -DCONFIG_QCOM_WDT_CORE=1\n")
    imports = versions(stock, "--show-modversions")
    providers = json.loads((ROOT / "references/nx809j-watchdog/reviewed/kernel-providers.json").read_text())
    targets = []
    for entry in providers:
        for source in [entry, *entry.get("included_sources", [])]:
            if sha(a.kernel_source / source["kernel_path"]) != source["sha256"]:
                raise SystemExit("Kernel provider source hash mismatch: " + source["kernel_path"])
        targets.append(str(Path(entry["kernel_path"]).with_suffix(".o")))
    make = ["make", "-C", str(a.kernel_source.resolve()), "O=" + str(out), "ARCH=arm64", "LLVM=1",
            "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1", "CONFIG_DEBUG_INFO_BTF=",
            "CONFIG_DEBUG_INFO_BTF_MODULES="]
    with (a.output / "providers-build.log").open("w") as log:
        subprocess.run(make + ["-j4", *targets], stdout=log, stderr=subprocess.STDOUT, check=True)
    source_crcs = {}
    for entry in providers:
        obj = out / Path(entry["kernel_path"]).with_suffix(".o")
        cmd = obj.with_name("." + obj.name + ".cmd").read_text()
        generated = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", cmd, re.M))
        for name, expected in entry["symbols"].items():
            if generated.get(name) != expected or imports.get(name) != expected:
                raise SystemExit("Kernel provider CRC mismatch: " + name)
            source_crcs[name] = generated[name]
    candidate_crcs = {}
    candidate_providers = []
    for path in a.provider_module:
        exports = versions(path, "--show-exports")
        matched = {}
        for name, crc in exports.items():
            if name not in imports or name in source_crcs:
                continue
            if crc != imports[name] or name in candidate_crcs:
                raise SystemExit("Candidate provider CRC mismatch or duplicate: " + name)
            candidate_crcs[name] = crc
            matched[name] = crc
        if not matched:
            raise SystemExit("Candidate provider supplies no unresolved imports: " + str(path))
        candidate_providers.append({"module": path.name, "sha256": sha(path), "exports": matched})
    symvers = a.output / "providers-diagnostic.symvers"
    owners = {name: p["module"].removesuffix(".ko") for p in candidate_providers for name in p["exports"]}
    symvers.write_text("".join(f"{source_crcs.get(name, candidate_crcs.get(name, crc))}\t{name}\t"
                               f"{owners.get(name, 'vmlinux')}\tEXPORT_SYMBOL\t\n"
                               for name, crc in imports.items()))
    flags = "-DCONFIG_QCOM_WATCHDOG_BARK_TIME=11000 -DCONFIG_QCOM_WATCHDOG_PET_TIME=9360 "
    flags += "-DCONFIG_QCOM_WATCHDOG_IPI_PING=1 -DCONFIG_QCOM_WATCHDOG_WAKEUP_ENABLE=1"
    flags += " -DCONFIG_QCOM_MINIDUMP_PANIC_DUMP=1 -DCONFIG_QCOM_FORCE_WDOG_BITE_ON_PANIC=1"
    flags += " -DCONFIG_QCOM_MINIDUMP=1"
    flags += f" -fmacro-prefix-map={module}=../soc-repo/drivers/soc/qcom"
    flags += f" -fdebug-prefix-map={module}=../soc-repo/drivers/soc/qcom"
    cmd = ["make", "-C", str(a.kernel_source.resolve()), "O=" + str(out), "ARCH=arm64", "LLVM=1",
           "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1", "CONFIG_DEBUG_INFO_BTF=",
           "CONFIG_DEBUG_INFO_BTF_MODULES=", "M=" + str(module), "KCFLAGS=" + flags,
           "KBUILD_EXTRA_SYMBOLS=" + str(symvers), "KBUILD_MODPOST_WARN=1", "modules"]
    with (a.output / "build.log").open("w") as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
    candidate = module / "qcom_wdt_core.ko"
    functions = subprocess.check_output(
        [sys.executable, str(ROOT / "tools/compare_ledtrig_functions.py"), "--stock", str(stock),
         "--candidate", str(candidate)], text=True)
    (a.output / "functions.json").write_text(functions)
    items = json.loads(functions)
    comparisons = {}
    for label, script, extra in [
        ("layout", "compare_aarch64_module_layout.py", []),
        ("runtime", "compare_module_runtime.py", ["--codetag-lines"]),
    ]:
        result = subprocess.check_output(
            [sys.executable, str(ROOT / "tools" / script), "--stock", str(stock),
             "--candidate", str(candidate), *extra], text=True)
        (a.output / (label + ".json")).write_text(result)
        comparisons[label] = json.loads(result)
    matching = sum(bool(x["stock"] and x["candidate"] and
                        x["stock"]["raw_sha256"] == x["candidate"]["raw_sha256"] and
                        x["direct_external_branches_match"]) for x in items.values())
    normalized = sum(bool(x["stock"] and x["candidate"] and
                          x["stock"]["normalized_internal_calls_sha256"] ==
                          x["candidate"]["normalized_internal_calls_sha256"] and
                          x["direct_external_branches_match"]) for x in items.values())
    stock_exports = versions(stock, "--show-exports")
    candidate_exports = versions(candidate, "--show-exports")
    candidate_imports = versions(candidate, "--show-modversions")
    report = {"stock_sha256": sha(stock), "candidate_sha256": sha(candidate),
              "matching_raw_functions": matching, "function_count": len(items),
              "matching_normalized_functions": normalized,
              "source_built_imports": source_crcs,
              "candidate_provider_modules": candidate_providers,
              "stock_diagnostic_imports": {n: c for n, c in imports.items()
                                           if n not in source_crcs and n not in candidate_crcs},
              "stock_exports": stock_exports, "candidate_exports": candidate_exports,
              "export_versions_match": stock_exports == candidate_exports,
              "layout_match": comparisons["layout"]["layout_match"],
              "runtime_match": comparisons["runtime"]["match"],
              "import_versions_match": imports == candidate_imports,
              "missing_stock_imports": sorted(set(imports) - set(candidate_imports)),
              "additional_imports": sorted(set(candidate_imports) - set(imports)),
              "different_import_versions": sorted(n for n in imports.keys() & candidate_imports.keys()
                                                  if imports[n] != candidate_imports[n]),
              "scope": "Offline diagnostic. Any unresolved provider CRCs come from stock. Configuration was inferred.",
              "state": "partial_diagnostic", "device_test": False}
    (a.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
