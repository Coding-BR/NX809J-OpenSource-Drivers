#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build qcom_soc_wdt offline with a verified stock core CRC dependency."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "references/nx809j-watchdog/qcom_soc_wdt.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    lines = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc for crc, name in (line.split()[:2] for line in lines.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock-dir", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--core-module", type=Path, help="Candidate core built separately for diagnosis")
    a = p.parse_args()
    a.output = a.output.resolve()
    manifest = json.loads(MANIFEST.read_text())
    stock = a.stock_dir / "qcom_soc_wdt.ko"
    core = a.stock_dir / "qcom_wdt_core.ko"
    if sha(stock) != manifest["stock_sha256"] or sha(core) != manifest["stock_provider"]["sha256"]:
        raise SystemExit("Stock module hash mismatch")
    imports = versions(stock, "--show-modversions")
    core_exports = versions(core, "--show-exports")
    core_imports = manifest["stock_provider"]["imports"]
    if any(imports.get(n) != c or core_exports.get(n) != c for n, c in core_imports.items()):
        raise SystemExit("Stock core CRC mismatch")
    core_provider = "stock"
    core_provider_sha256 = sha(core)
    if a.core_module:
        candidate_exports = versions(a.core_module, "--show-exports")
        if any(candidate_exports.get(n) != c for n, c in core_imports.items()):
            raise SystemExit("Candidate core CRC mismatch")
        core_imports = {n: candidate_exports[n] for n in core_imports}
        core_provider = "candidate_diagnostic"
        core_provider_sha256 = sha(a.core_module)
    a.output.mkdir()
    kernel_out = a.output / "kernel-out"
    shutil.copytree(a.kernel_out, kernel_out, symlinks=True)
    targets = []
    for entry in manifest["kernel_sources"]:
        source = a.kernel_source / entry["kernel_path"]
        if sha(source) != entry["sha256"]:
            raise SystemExit("Kernel source hash mismatch: " + str(source))
        targets.append(str(Path(entry["kernel_path"]).with_suffix(".o")))
    make = ["make", "-C", str(a.kernel_source.resolve()), "O=" + str(kernel_out),
            "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
            "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES="]
    with (a.output / "build.log").open("w") as log:
        subprocess.run(make + targets, stdout=log, stderr=subprocess.STDOUT, check=True)
    crcs = {}
    for entry in manifest["kernel_sources"]:
        obj = kernel_out / Path(entry["kernel_path"]).with_suffix(".o")
        cmd = obj.with_name("." + obj.name + ".cmd").read_text()
        found = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", cmd, re.M))
        for name in entry["symbols"]:
            if found.get(name) != imports.get(name):
                raise SystemExit("Source kernel CRC mismatch: " + name)
            crcs[name] = found[name]
    if set(crcs) | set(core_imports) != set(imports):
        raise SystemExit("Import coverage mismatch")
    module = a.output / "module"
    module.mkdir()
    for entry in manifest["sources"]:
        source = ROOT / entry["local_path"]
        if sha(source) != entry["sha256"]:
            raise SystemExit("Donor source hash mismatch: " + str(source))
        dest = module / entry["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
    for patch in manifest["patches"]:
        dest = module / patch["path"]
        data = dest.read_text()
        if data.count(patch["before"]) != 1:
            raise SystemExit("Patch does not match exactly once: " + str(dest))
        dest.write_text(data.replace(patch["before"], patch["after"]))
    shutil.copyfile(ROOT / manifest["makefile"], module / "Makefile")
    lines = [f"{crc}\t{name}\tvmlinux\tEXPORT_SYMBOL\t\n" for name, crc in crcs.items()]
    lines += [f"{crc}\t{name}\tqcom_wdt_core\tEXPORT_SYMBOL\t\n"
              for name, crc in core_imports.items()]
    symvers = a.output / "providers.symvers"
    symvers.write_text("".join(lines))
    with (a.output / "build.log").open("a") as log:
        subprocess.run(make + ["M=" + str(module), "KCFLAGS=-fmacro-prefix-map=" + str(module)
                               + "=../soc-repo", "KBUILD_EXTRA_SYMBOLS=" + str(symvers),
                               "modules"], stdout=log, stderr=subprocess.STDOUT, check=True)
    candidate = module / "qcom_soc_wdt.ko"
    reports = {}
    for label, script, extra in [
        ("functions", "compare_ledtrig_functions.py", []),
        ("layout", "compare_aarch64_module_layout.py", []),
        ("runtime", "compare_module_runtime.py", ["--codetag-lines"]),
    ]:
        result = subprocess.check_output([sys.executable, str(ROOT / "tools" / script),
                                          "--stock", str(stock), "--candidate", str(candidate),
                                          *extra], text=True)
        (a.output / (label + ".json")).write_text(result)
        reports[label] = json.loads(result)
    functions = reports["functions"]
    matching = sum(bool(x["stock"] and x["candidate"] and
                        x["stock"]["raw_sha256"] == x["candidate"]["raw_sha256"] and
                        x["direct_external_branches_match"]) for x in functions.values())
    report = {"scope": "Offline diagnostic. Core provider may still be partial.",
              "stock_sha256": sha(stock), "candidate_sha256": sha(candidate),
              "source_built_imports": len(crcs), "core_imports": core_imports,
              "core_provider": core_provider, "core_provider_sha256": core_provider_sha256,
              "import_versions_match": versions(candidate, "--show-modversions") == imports,
              "matching_raw_functions": matching, "function_count": len(functions),
              "layout_match": reports["layout"]["layout_match"],
              "runtime_match": reports["runtime"]["match"],
              "state": "partial_diagnostic", "device_test": False}
    (a.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
