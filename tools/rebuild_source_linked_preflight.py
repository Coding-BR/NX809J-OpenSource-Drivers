#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build a source-linked candidate twice with the original release metadata."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    result = subprocess.run(["modprobe", option, str(path)], text=True, capture_output=True)
    if result.returncode:
        if not result.stdout and "No data available" in result.stderr:
            return {}
        raise RuntimeError(result.stderr)
    return {n: c for c, n in (line.split() for line in result.stdout.splitlines())}


def field(path, name):
    return sorted(subprocess.check_output(["modinfo", "-F", name, str(path)], text=True).splitlines())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "diagnostic", "stock", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--module", required=True)
    p.add_argument("--reference", required=True)
    p.add_argument("--provider", action="append", default=[], help="name=diagnostic-directory")
    a = p.parse_args()
    if not re.fullmatch(r"[a-z0-9_][a-z0-9_-]*", a.module) or not re.fullmatch(r"[a-z0-9_-]+", a.reference):
        p.error("Invalid module or reference")
    for key in ("kernel_source", "diagnostic", "stock", "output"):
        setattr(a, key, getattr(a, key).resolve())
    if a.output.exists() or any(c in str(a.output) for c in " ()"):
        p.error("Use a new output path without spaces or parentheses")
    if "12833971" not in subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]:
        p.error("Unexpected Clang")
    ref = ROOT / "references" / a.reference
    config = json.loads((ref / "diagnostic.json").read_text())
    sources = json.loads((ref / "sources.json").read_text())
    report = json.loads((a.diagnostic / "report.json").read_text())
    seed = a.diagnostic / "kernel-out"
    if (sha(a.stock) != config["stock_sha256"] or sha(seed / ".config") != CONFIG
            or report["stock_sha256"] != sha(a.stock)
            or report["candidate_sha256"] != sha(a.diagnostic / "module" / (a.module + ".ko"))
            or not report["normalized_runtime_match"] or not report["export_versions_match"]
            or report["function_count"] <= 0
            or report["matching_raw_functions"] != report["function_count"]):
        p.error("Unexpected or incomplete diagnostic")
    for entry in sources + config.get("evidence", []):
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            p.error("Pinned input changed: " + entry["path"])
    providers = {}
    for item in a.provider:
        name, sep, path = item.partition("=")
        if not sep or name in providers:
            p.error("Invalid provider argument")
        providers[name] = Path(path).resolve()
    specs = {item["module"]: item["reference"] for item in config.get("source_providers", [])}
    if set(providers) != set(specs):
        p.error("Provider set differs from reference")
    original = versions(a.stock, "--show-modversions")
    symbols = config.get("provider_symbols", {})
    combined = [line.split("\t") for line in (a.diagnostic / "providers.symvers").read_text().splitlines()
                if line.split("\t")[1] not in symbols]
    states = {}
    provider_exceptions = {}
    provider_function_checks = {}
    provider_data_checks = {}
    for name, directory in providers.items():
        child = json.loads((directory / "report.json").read_text())
        child_config = json.loads((ROOT / "references" / specs[name] / "diagnostic.json").read_text())
        module = directory / "module" / (name + ".ko")
        if (child["stock_sha256"] != child_config["stock_sha256"] or child["candidate_sha256"] != sha(module)
                or child["state"] not in ("offline_source_match", "partial_diagnostic")):
            p.error("Unexpected provider: " + name)
        if (not child["normalized_runtime_match"] or
                (config.get("audit_partial_provider_imports") and child["state"] == "partial_diagnostic")):
            # A target may explicitly permit a known partial provider for
            # diagnostic builds. Record its exact function differences.
            allowed = config.get("partial_provider_runtime_exceptions", {}).get(
                name, [] if child["normalized_runtime_match"] else None)
            if child["state"] != "partial_diagnostic" or not isinstance(allowed, list):
                p.error("Unapproved provider runtime mismatch: " + name)
            original_provider = a.stock.parent / (name + ".ko")
            if sha(original_provider) != child["stock_sha256"]:
                p.error("Unexpected original provider: " + name)
            # Recompute comparisons from both ELF files rather than trusting
            # an independently editable report in the provider directory.
            comparison = subprocess.check_output([
                sys.executable, str(ROOT / "tools/compare_ledtrig_functions.py"),
                "--stock", str(original_provider), "--candidate", str(module)], text=True)
            functions = json.loads(comparison)
            differences = sorted(n for n, v in functions.items()
                                 if not (v["stock"] and v["candidate"]
                                 and v["direct_external_branches_match"]
                                 and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"]))
            if differences != sorted(allowed) or len(functions) != child["function_count"]:
                p.error("Unexpected provider function differences: " + name)
            provider_exceptions[name] = differences
            imported = sorted(symbol for symbol, owner in symbols.items() if owner == name)
            data = config.get("partial_provider_data_symbols", {}).get(name, [])
            if not isinstance(data, list) or len(set(data)) != len(data) or not set(data) <= set(imported):
                p.error("Invalid partial provider data list: " + name)
            function_imports = sorted(set(imported) - set(data))
            if not imported or any(symbol not in functions or symbol in differences
                    or not functions[symbol]["stock"] or not functions[symbol]["candidate"]
                    or not functions[symbol]["direct_external_branches_match"]
                    or functions[symbol]["stock"]["raw_sha256"] != functions[symbol]["candidate"]["raw_sha256"]
                    for symbol in function_imports):
                p.error("Partial provider has unmatched imported functions: " + name)
            provider_function_checks[name] = function_imports
            if data:
                verified = sorted(set(functions) - set(differences))
                imports = sorted(versions(original_provider, "--show-modversions"))
                checked = subprocess.check_output([
                    sys.executable, str(ROOT / "tools/check_module_data_exports.py"),
                    "--stock", str(original_provider), "--candidate", str(module),
                    "--object", *data, "--verified-function", *verified,
                    "--verified-import", *imports], text=True)
                provider_data_checks[name] = json.loads(checked)
        states[name] = child["state"]
        exports = versions(module, "--show-exports")
        rows = [line.split("\t") for line in (directory / "module/Module.symvers").read_text().splitlines()]
        for symbol, owner in symbols.items():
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
    data_checks = []
    for label in ("a", "b"):
        out = a.output / label
        out.mkdir()
        kernel, module = out / "kernel-out", out / "module"
        shutil.copytree(seed, kernel, symlinks=True)
        module.mkdir()
        for entry in sources:
            target = Path(entry["target"])
            if target.is_absolute() or ".." in target.parts:
                p.error("Invalid source target")
            dest = module / target
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / entry["path"], dest)
        # Only normalize the module license tag to the stock spelling.
        # The source files remain unchanged and the transformation is reported.
        for edit in config.get("build_metadata_replacements", []):
            target = Path(edit["target"])
            if target.is_absolute() or ".." in target.parts or target.as_posix() not in {e["target"] for e in sources}:
                p.error("Invalid metadata target")
            if (edit["before"], edit["after"]) != ('MODULE_LICENSE("GPL v2");', 'MODULE_LICENSE("GPL");'):
                p.error("Unsupported metadata replacement")
            dest = module / target
            contents = dest.read_text()
            if contents.count(edit["before"]) != 1:
                p.error("Metadata replacement does not match exactly once")
            dest.write_text(contents.replace(edit["before"], edit["after"], 1))
        conf = kernel / ".config"
        text = conf.read_text()
        if text.count('CONFIG_LOCALVERSION="-4k"') != 1:
            p.error("Unexpected local version")
        conf.write_text(text.replace('CONFIG_LOCALVERSION="-4k"', 'CONFIG_LOCALVERSION="-maybe-dirty-4k"'))
        flags = (f"-fmacro-prefix-map={module}={config['macro_prefix']} "
                 f"-fdebug-prefix-map={module}=../soc-repo/drivers/soc/qcom/zte "
                 f"-fdebug-prefix-map={kernel}=../nx809j-kernel-out")
        for define in config.get("config_defines", []):
            if not re.fullmatch(r"CONFIG_[A-Z0-9_]+(?:=[01])?", define):
                p.error("Invalid configuration define")
            flags += " -D" + define
        for warning in config.get("nonfatal_warnings", []):
            if warning not in {"macro-redefined", "shift-count-overflow"}:
                p.error("Unsupported nonfatal warning")
            flags += " -Wno-error=" + warning
        for inc in config.get("module_include_dirs", []):
            flags += " -I" + str(module / inc)
        for inc in config.get("module_forced_includes", []):
            path = (module / inc).resolve()
            if not path.is_relative_to(module) or not path.is_file():
                p.error("Invalid forced include")
            flags += " -include " + str(path)
        base = ["make", "-C", str(a.kernel_source), "O=" + str(kernel), "ARCH=arm64", "LLVM=1", "KBUILD_NOCMDDEP=1"]
        for stage, options in (("sync", ["syncconfig"]), ("prepare", ["prepare"]),
                               ("module", ["KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
                                           "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=",
                                           "M=" + str(module), "KCFLAGS=" + flags,
                                           "KBUILD_EXTRA_SYMBOLS=" + str(symvers), "modules"])):
            with (out / (stage + ".log")).open("w") as log:
                subprocess.run(base + options, stdout=log, stderr=subprocess.STDOUT, check=True)
        candidate = module / (a.module + ".ko")
        hashes.append(sha(candidate))
        runtime_options = ["--codetag-lines", "--named-bss"]
        if config.get("symbol_map"):
            runtime_options += ["--symbol-map", str(ROOT / config["symbol_map"])]
        tests = [("functions.json", "compare_ledtrig_functions.py", []),
                 ("runtime.json", "compare_module_runtime.py", runtime_options)]
        if config.get("kcfi_symbols"):
            tests.append(("kcfi.json", "check_zte_misc_kcfi.py",
                          [arg for n in config["kcfi_symbols"] for arg in ("--symbol", n)]))
        for filename, tool, options in tests:
            with (out / filename).open("w") as log:
                subprocess.run([sys.executable, str(ROOT / "tools" / tool), "--stock", str(a.stock),
                                "--candidate", str(candidate), *options], stdout=log, check=True)
        functions = json.loads((out / "functions.json").read_text())
        if config.get("kcfi_symbols"):
            kcfi = json.loads((out / "kcfi.json").read_text())
            if set(kcfi) != set(config["kcfi_symbols"]) or not all(v["match"] for v in kcfi.values()):
                p.error("KCFI export comparison failed")
        if config.get("data_exports"):
            verified = sorted(n for n, v in functions.items() if v["stock"] and v["candidate"]
                              and v["direct_external_branches_match"]
                              and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"])
            checked = subprocess.check_output([
                sys.executable, str(ROOT / "tools/check_module_data_exports.py"),
                "--stock", str(a.stock), "--candidate", str(candidate),
                "--object", *config["data_exports"], "--verified-function", *verified,
                "--verified-import", *sorted(original)], text=True)
            data_checks.append(json.loads(checked))
            (out / "data-exports.json").write_text(checked)
        matches = sum(bool(v["stock"] and v["candidate"] and v["direct_external_branches_match"]
                           and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"])
                      for v in functions.values())
        runtime = json.loads((out / "runtime.json").read_text())
        if (matches != report["function_count"] or len(functions) != report["function_count"]
                or not runtime["object_normalized_match"]
                or any(versions(candidate, opt) != versions(a.stock, opt)
                       for opt in ("--show-modversions", "--show-exports"))
                or any(field(candidate, key) != field(a.stock, key) for key in
                       ("vermagic", "license", "depends", "alias", "firmware", "parm", "softdep"))):
            p.error("Candidate comparison failed")
    if hashes[0] != hashes[1]:
        p.error("Independent ELF builds differ")
    if data_checks and data_checks[0] != data_checks[1]:
        p.error("Independent data export checks differ")
    result = dict(state="offline_match_with_partial_provider" if "partial_diagnostic" in states.values()
                  else "offline_source_match", stock_sha256=sha(a.stock), candidate_sha256=hashes[0],
                  build_sha256=hashes, identical_elf=True, function_count=report["function_count"],
                  matching_raw_functions=report["function_count"], normalized_runtime_match=True,
                  versions_match=True, exports_match=True, provider_counts=report["provider_counts"],
                  module_provider_states=states, provider_runtime_exceptions=provider_exceptions, provider_function_checks=provider_function_checks, provider_data_checks=provider_data_checks, kcfi_exports_match=len(config.get("kcfi_symbols", [])), data_exports=data_checks[0] if data_checks else {}, build_metadata_replacements=config.get("build_metadata_replacements", []), localversion="-maybe-dirty-4k", device_test=False)
    (a.output / "audit.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
