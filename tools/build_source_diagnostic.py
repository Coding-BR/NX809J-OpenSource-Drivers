#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build a registered candidate with source-generated kernel CRCs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    result = subprocess.run(["modprobe", option, str(path)], text=True, capture_output=True)
    if result.returncode and not (not result.stdout and "No data available" in result.stderr):
        raise RuntimeError(result.stderr)
    return {name: crc for crc, name in (line.split() for line in result.stdout.splitlines())}


def cache_fingerprint(reference, stock, kernel, kernel_out, compiler, visiting=()):
    """Identify pinned inputs for reuse within one offline build session."""
    if reference in visiting:
        raise SystemExit("Cyclic source provider: " + reference)
    directory = ROOT / "references" / reference
    config = json.loads((directory / "diagnostic.json").read_text())
    if any(config.get(k) for k in ("source_provider", "type_provider", "boot_source_providers")):
        raise SystemExit("Provider cache does not support legacy provider modes")
    digest = hashlib.sha256()
    for path in (directory / "diagnostic.json", directory / "sources.json",
                 directory / "kernel-providers.json", stock, kernel_out / ".config"):
        digest.update(bytes.fromhex(sha(path)))
    for entry in json.loads((directory / "sources.json").read_text()):
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise SystemExit("Candidate source hash mismatch: " + entry["path"])
    for entry in (json.loads((directory / "kernel-providers.json").read_text())
                  + config.get("included_kernel_sources", [])):
        if sha(kernel / entry["kernel_path"]) != entry["sha256"]:
            raise SystemExit("Kernel source hash mismatch: " + entry["kernel_path"])
    for entry in config.get("evidence", []):
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise SystemExit("Evidence hash mismatch: " + entry["path"])
    for key in ("anonymous_rodata_map", "symbol_map"):
        if config.get(key):
            digest.update(sha(ROOT / config[key]).encode())
    digest.update((compiler or "").encode())
    digest.update(sha(Path(__file__).resolve()).encode())
    for name in ("compare_ledtrig_functions.py", "compare_module_runtime.py",
                 "check_zte_misc_kcfi.py", "check_module_data_exports.py", "compare_export_objects.py"):
        digest.update(sha(ROOT / "tools" / name).encode())
    if config.get("runtime_symbol_order"):
        digest.update(sha(ROOT / "tools/compare_symbol_order_runtime.py").encode())
    for spec in config.get("source_providers", []):
        child = cache_fingerprint(spec["reference"], stock.parent / (spec["module"] + ".ko"),
                                  kernel, kernel_out, compiler, (*visiting, reference))
        digest.update(child.encode())
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock", "test-python", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--module", required=True)
    parser.add_argument("--reference", help="Registered reference directory name")
    parser.add_argument("--provider-stock", type=Path)
    parser.add_argument("--provider-directory", type=Path)
    parser.add_argument("--boot-manifest", type=Path)
    parser.add_argument("--provider-cache", type=Path,
                        help="Reuse verified source providers within a single build session")
    parser.add_argument("--prepared-kernel", action="store_true",
                        help="Reuse the prepared NX809J kernel tree, forcing every audited source object to rebuild")
    a = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9_][a-z0-9_-]*", a.module):
        raise SystemExit("Invalid module name")
    reference_name = a.reference or ("nx809j-" + a.module.replace("_", "-"))
    if not re.fullmatch(r"nx809j-[a-z0-9-]+", reference_name):
        raise SystemExit("Invalid reference name")
    reference = ROOT / "references" / reference_name
    config = json.loads((reference / "diagnostic.json").read_text())
    compiler = None
    if config.get("required_clang_build") or a.provider_cache or a.prepared_kernel:
        compiler = subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]
        if (config.get("required_clang_build")
                and not re.search(r"\b" + re.escape(str(config["required_clang_build"])) + r"\b", compiler)):
            raise SystemExit("Required Clang build is unavailable: " + str(config["required_clang_build"]))
    if a.prepared_kernel:
        if (sha(a.kernel_out / ".config") !=
                "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"
                or not re.search(r"\b12833971\b", compiler or "")
                or not (a.kernel_out / "include/generated/autoconf.h").is_file()
                or not (a.kernel_out / "include/config/auto.conf").is_file()):
            raise SystemExit("Unexpected prepared NX809J kernel or compiler")
        if config.get("source_provider") or config.get("type_provider") or config.get("boot_source_providers"):
            raise SystemExit("Prepared kernel does not support legacy provider modes")
        if config.get("source_providers") and not a.provider_cache:
            raise SystemExit("Prepared kernel requires a provider cache for source providers")
    kernel, out = a.kernel_source.resolve(), a.output.resolve()
    cache_session = os.environ.get("NX809J_PROVIDER_CACHE_SESSION")
    if a.provider_cache and not cache_session:
        raise SystemExit("Provider cache requires a unique session identifier")
    if a.provider_cache and (config.get("source_provider") or config.get("type_provider")
                             or config.get("boot_source_providers")):
        raise SystemExit("Provider cache does not support legacy provider modes")
    fingerprint = None
    if a.provider_cache:
        fingerprint = cache_fingerprint(reference_name, a.stock, kernel, a.kernel_out.resolve(), compiler)
    if sha(a.stock) != config["stock_sha256"]:
        raise SystemExit("Unexpected stock module")
    for entry in config.get("evidence", []):
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise SystemExit("Evidence hash mismatch: " + entry["path"])
    manifest = json.loads((reference / "kernel-providers.json").read_text())
    sources = json.loads((reference / "sources.json").read_text())
    for entry in manifest:
        if sha(kernel / entry["kernel_path"]) != entry["sha256"]:
            raise SystemExit("Kernel source hash mismatch: " + entry["kernel_path"])
    for entry in sources:
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise SystemExit("Candidate source hash mismatch: " + entry["path"])
    for entry in config.get("included_kernel_sources", []):
        relative = Path(entry["kernel_path"])
        parent = Path(entry["included_by"])
        if (relative.is_absolute() or parent.is_absolute()
                or ".." in relative.parts or ".." in parent.parts):
            raise SystemExit("Invalid included kernel source")
        source, includer = kernel / relative, kernel / parent
        if sha(source) != entry["sha256"]:
            raise SystemExit("Included kernel source hash mismatch: " + str(relative))
        include = re.escape(str(source.relative_to(includer.parent)).encode())
        if not re.search(rb'^\s*#\s*include\s+"' + include + rb'"', includer.read_bytes(), re.M):
            raise SystemExit("Kernel source inclusion not found: " + str(relative))
    out.mkdir()
    provider_exports = {}
    provider_name = config.get("source_provider")
    type_provider = config.get("type_provider")
    if type_provider and (provider_name or config.get("source_providers") or not a.provider_stock):
        raise SystemExit("A type probe requires its pinned original provider")
    source_providers = config.get("source_providers", [])
    boot_providers = config.get("boot_source_providers", {})
    if boot_providers and (source_providers or provider_name or type_provider
                           or not a.provider_directory or not a.boot_manifest):
        raise SystemExit("Boot source providers require a boot manifest and stock directory")
    provider_symbols = config.get("provider_symbols", {})
    provider_versions = {}
    provider_states = {}
    if source_providers and (provider_name or not a.provider_directory):
        raise SystemExit("Source providers require a stock module directory")
    if source_providers:
        build = a.kernel_out.resolve()
        for spec in source_providers:
            name = spec["module"]
            if not re.fullmatch(r"[a-z0-9_][a-z0-9_-]*", name):
                raise SystemExit("Invalid provider name")
            provider = (a.provider_cache.resolve() / name if a.provider_cache
                        else out / ("provider-" + name))
            command = [str(a.test_python), str(Path(__file__).resolve()),
                       "--module", name, "--reference", spec["reference"],
                       "--kernel-source", str(kernel), "--kernel-out", str(build),
                       "--stock", str(a.provider_directory.resolve() / (name + ".ko")),
                       "--test-python", str(a.test_python), "--output", str(provider),
                       "--provider-directory", str(a.provider_directory.resolve())]
            if spec.get("provider_stock"):
                nested = spec["provider_stock"]
                if not re.fullmatch(r"[a-z0-9_][a-z0-9_-]*", nested):
                    raise SystemExit("Invalid nested provider")
                command += ["--provider-stock", str(a.provider_directory.resolve() / (nested + ".ko"))]
            if a.provider_cache:
                command += ["--provider-cache", str(a.provider_cache.resolve())]
            if a.prepared_kernel:
                command += ["--prepared-kernel"]
            if a.provider_cache and provider.exists():
                certificate = json.loads((provider / "cache-certificate.json").read_text())
                expected = cache_fingerprint(spec["reference"], a.provider_directory / (name + ".ko"),
                                             kernel, a.kernel_out.resolve(), compiler)
                provider_config = json.loads(
                    (ROOT / "references" / spec["reference"] / "diagnostic.json").read_text())
                allowed_states = {"offline_source_match"}
                if provider_config.get("allow_partial_cache") and not provider_config.get("require_source_match"):
                    allowed_states.add("partial_diagnostic")
                if (certificate["session"] != cache_session or certificate["fingerprint"] != expected
                        or certificate["report_sha256"] != sha(provider / "report.json")
                        or certificate["candidate_sha256"] != sha(provider / "module" / (name + ".ko"))
                        or json.loads((provider / "report.json").read_text())["state"] not in allowed_states):
                    raise SystemExit("Invalid provider cache: " + name)
            else:
                with (out / ("provider-" + name + ".log")).open("w") as stream:
                    subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, check=True)
            if not a.provider_cache:
                build = provider / "kernel-out"
            exports = versions(provider / "module" / (name + ".ko"), "--show-exports")
            provider_states[name] = json.loads((provider / "report.json").read_text())["state"]
            for symbol, owner in provider_symbols.items():
                if owner == name:
                    if symbol not in exports:
                        raise SystemExit("Missing source provider export: " + symbol)
                    provider_versions[symbol] = exports[symbol]
        if set(provider_versions) != set(provider_symbols):
            raise SystemExit("Unknown source provider")
    elif provider_name:
        if provider_name != "zlog_exception" or a.provider_stock is None:
            raise SystemExit("A supported source provider and its stock module are required")
        provider = out / "provider-zlog-exception"
        command = [str(a.test_python), str(ROOT / "tools/build_zlog_exception_source_abi.py"),
                   "--kernel-source", str(kernel), "--kernel-out", str(a.kernel_out.resolve()),
                   "--stock", str(a.provider_stock.resolve()), "--test-python", str(a.test_python),
                   "--output", str(provider)]
        with (out / "provider-build.log").open("w") as stream:
            subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, check=True)
        build = provider / "kernel-out"
        provider_exports = versions(provider / "module/zlog_exception.ko", "--show-exports")
    else:
        build = out / "kernel-out"
        shutil.copytree(a.kernel_out, build, symlinks=True)
    if a.provider_cache and source_providers:
        # Provider objects are immutable in the cache. The current module gets
        # its own Kbuild output and the checked provider exports in symvers.
        build = out / "kernel-out"
        shutil.copytree(a.kernel_out, build, symlinks=True)
    # Nested providers own the build tree. Expose a stable path to callers.
    if build != out / "kernel-out":
        (out / "kernel-out").symlink_to(build.relative_to(out), target_is_directory=True)
    make = ["make", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
            "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
            "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES="]
    if a.prepared_kernel:
        # Only discard audited objects inside the new, private copy. Kbuild may
        # otherwise rebuild Rust solely because the output directory changed.
        if build != out / "kernel-out" or build.is_symlink():
            raise SystemExit("Prepared kernel requires a private build copy")
        for entry in manifest:
            relative = Path(entry["kernel_path"])
            if relative.is_absolute() or ".." in relative.parts:
                raise SystemExit("Invalid kernel source path")
            obj = build / relative.with_suffix(".o")
            for path in (obj, obj.with_name("." + obj.name + ".cmd")):
                if not path.resolve().is_relative_to(build.resolve()):
                    raise SystemExit("Kernel object outside private copy")
                path.unlink(missing_ok=True)
        make.append("KBUILD_NOCMDDEP=1")

    def run(cmd, log):
        with (out / log).open("w") as stream:
            subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT, check=True)

    targets = [str(Path(e["kernel_path"]).with_suffix(".o")) for e in manifest]
    # Separate Kbuild goals can invoke overlapping sub-makes in the same directory.
    run(make + ["-j1", *targets], "kernel-build.log")
    if boot_providers:
        for name, path in boot_providers.items():
            if (not re.fullmatch(r"[a-z0-9_]+", name)
                    or path != f"references/nx809j-boot-candidates/{name}.json"):
                raise SystemExit("Invalid boot source provider")
        provider_config = out / "boot-provider-config.json"
        provider_config.write_text(json.dumps({"module_providers": boot_providers}, indent=2) + "\n")
        env = os.environ.copy()
        env["TEST_PYTHON"] = str(a.test_python.resolve())
        command = [str(a.test_python), str(ROOT / "tools/build_module_export_providers.py"),
                   "--root", str(ROOT), "--manifest", str(provider_config),
                   "--boot-manifest", str(a.boot_manifest.resolve()),
                   "--stock-dir", str(a.provider_directory.resolve()),
                   "--kernel-source", str(kernel), "--kernel-out", str(build),
                   "--output-dir", str(out / "boot-providers"),
                   "--report", str(out / "boot-providers.json")]
        with (out / "boot-providers-build.log").open("w") as stream:
            subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, env=env, check=True)
        built = json.loads((out / "boot-providers.json").read_text())
        for symbol, owner in provider_symbols.items():
            if owner not in boot_providers or symbol not in built[owner]["exports"]:
                raise SystemExit("Missing boot provider export: " + symbol)
            provider_versions[symbol] = built[owner]["exports"][symbol]["compiled_crc"]
    if type_provider:
        if sha(a.provider_stock) != type_provider["stock_sha256"]:
            raise SystemExit("Type probe provider hash mismatch")
        evidence = type_provider.get("signature_evidence")
        if evidence and sha(ROOT / evidence["path"]) != evidence["sha256"]:
            raise SystemExit("Type probe signature evidence hash mismatch")
        probe = out / "type-probe"
        probe.mkdir()
        headers = type_provider.get("headers", [])
        files = [(type_provider["source"], "probe.c")]
        if headers:
            files += [(entry, entry["name"]) for entry in headers]
        else:
            files.append((type_provider["header"], type_provider.get("header_name", "walt.h")))
        for entry, target in files:
            target = Path(target)
            if target.is_absolute() or ".." in target.parts:
                raise SystemExit("Invalid type probe file name")
            if sha(ROOT / entry["path"]) != entry["sha256"]:
                raise SystemExit("Type probe source hash mismatch: " + entry["path"])
            (probe / target).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / entry["path"], probe / target)
        probe_flags = type_provider.get("make_flags", "-DCONFIG_SCHED_WALT=1")
        (probe / "Makefile").write_text("obj-m += probe.o\nccflags-y += " + probe_flags + "\n")
        run(make + ["M=" + str(probe), "probe.o"], "type-probe-build.log")
        command = (probe / ".probe.o.cmd").read_text()
        provider_exports = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", command, re.M))
        original_exports = versions(a.provider_stock, "--show-exports")
        kernel_type_symbols = set(type_provider.get("kernel_type_symbols", []))
        target_imports = versions(a.stock, "--show-modversions")
        if not kernel_type_symbols <= set(provider_exports):
            raise SystemExit("Missing kernel type probe symbols")
        if any((target_imports if n in kernel_type_symbols else original_exports).get(n) != c
               for n, c in provider_exports.items()) or not provider_exports:
            raise SystemExit("Type probe does not match the original provider")
    imports = versions(a.stock, "--show-modversions")
    found = {}
    for entry in manifest:
        obj = build / Path(entry["kernel_path"]).with_suffix(".o")
        generated = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$",
                                    obj.with_name("." + obj.name + ".cmd").read_text(), re.M))
        for name, crc in entry["symbols"].items():
            if generated.get(name) != crc:
                raise SystemExit("Kernel CRC mismatch: " + name)
            if name in imports and imports[name] != crc:
                raise SystemExit("Stock CRC mismatch: " + name)
            found[name] = {"crc": crc, "source": entry["kernel_path"]}
    provider_imports = config.get("provider_imports", {})
    imports_from_sources = {**provider_imports, **provider_versions}
    for name, crc in provider_imports.items():
        if provider_exports.get(name) != crc or imports.get(name) != crc:
            raise SystemExit("Source provider CRC mismatch: " + name)
    for name, crc in provider_versions.items():
        if name in imports and imports[name] != crc:
            raise SystemExit("Source provider CRC mismatch: " + name)
    if set(found) != (set(imports) - set(imports_from_sources)) | set(config["extra_imports"]):
        raise SystemExit("Kernel import coverage mismatch")
    # Some kernel source objects are shipped as vendor modules. Preserve their
    # module ownership only after checking the generated and original CRCs.
    kernel_export_owners = config.get("kernel_export_owners", {})
    kernel_owner_modules = config.get("kernel_owner_modules", {})
    if set(kernel_export_owners.values()) != set(kernel_owner_modules):
        raise SystemExit("Invalid kernel object owner mapping")
    for owner, spec in kernel_owner_modules.items():
        if (not a.provider_directory or not re.fullmatch(r"[a-z0-9_-]+", owner)
                or spec["file"] != owner + ".ko"):
            raise SystemExit("Invalid kernel object owner")
        stock_owner = a.provider_directory / spec["file"]
        if sha(stock_owner) != spec["sha256"]:
            raise SystemExit("Kernel object owner hash mismatch: " + owner)
        owner_exports = versions(stock_owner, "--show-exports")
        for symbol, mapped_owner in kernel_export_owners.items():
            if mapped_owner == owner and (symbol not in found or owner_exports.get(symbol) != found[symbol]["crc"]):
                raise SystemExit("Kernel object owner CRC mismatch: " + symbol)
    symvers = out / "providers.symvers"
    lines = [f"{v['crc']}\t{n}\t{kernel_export_owners.get(n, 'vmlinux')}\tEXPORT_SYMBOL\t\n" for n, v in sorted(found.items())]
    provider_owner = type_provider["name"] if type_provider else provider_name
    kernel_type_symbols = set(type_provider.get("kernel_type_symbols", [])) if type_provider else set()
    lines += [f"{c}\t{n}\t{'vmlinux' if n in kernel_type_symbols else provider_owner}\tEXPORT_SYMBOL\t\n"
              for n, c in sorted(provider_imports.items())]
    lines += [f"{c}\t{n}\t{provider_symbols[n]}\tEXPORT_SYMBOL\t\n"
              for n, c in sorted(provider_versions.items())]
    symvers.write_text("".join(lines))
    module = out / "module"
    module.mkdir()
    copied = set()
    for entry in sources:
        source = ROOT / entry["path"]
        target = Path(entry.get("target", source.name))
        if target.is_absolute() or ".." in target.parts or target in copied:
            raise SystemExit("Invalid or duplicate source target: " + str(target))
        copied.add(target)
        (module / target).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, module / target)
    for entry in config.get("source_replacements", []):
        target = Path(entry["kernel_path"])
        if target not in copied:
            raise SystemExit("Replacement target is not a verified source: " + str(target))
        path = module / target
        data = path.read_bytes()
        before, after = entry["before"].encode(), entry["after"].encode()
        if not before or data.count(before) != 1:
            raise SystemExit("Replacement does not match exactly once: " + str(target))
        path.write_bytes(data.replace(before, after))
    prefix = config.get("macro_prefix", "../soc-repo/drivers/zte")
    flags = (f"-fmacro-prefix-map={module}={prefix} "
             f"-fdebug-prefix-map={module}=../soc-repo/drivers/zte "
             f"-fdebug-prefix-map={build}=../nx809j-kernel-out")
    for define in config.get("config_defines", []):
        if not re.fullmatch(r"CONFIG_[A-Z0-9_]+(?:=[01])?", define):
            raise SystemExit("Invalid configuration define")
        flags += " -D" + define
    for warning in config.get("nonfatal_warnings", []):
        if warning not in {"macro-redefined", "shift-count-overflow"}:
            raise SystemExit("Unsupported nonfatal warning")
        flags += " -Wno-error=" + warning
    for directory in config.get("module_include_dirs", []):
        include = (module / directory).resolve()
        if not include.is_relative_to(module) or not include.is_dir():
            raise SystemExit("Invalid module include directory")
        flags += " -I" + str(include)
    for directory in config.get("kernel_include_dirs", []):
        relative = Path(directory)
        include = kernel / relative
        if relative.is_absolute() or ".." in relative.parts or not include.is_dir():
            raise SystemExit("Invalid kernel include directory")
        flags += " -I" + str(include)
    for filename in config.get("module_forced_includes", []):
        include = (module / filename).resolve()
        if not include.is_relative_to(module) or not include.is_file():
            raise SystemExit("Invalid forced include")
        flags += " -include " + str(include)
    for item in config.get("module_prefix_maps", []):
        source = (module / item["directory"]).resolve()
        replacement = item["prefix"]
        if (not source.is_relative_to(module) or not source.is_dir()
                or not re.fullmatch(r"[A-Za-z0-9_./-]+", replacement)):
            raise SystemExit("Invalid module prefix map")
        flags += f" -fmacro-prefix-map={source}={replacement}"
    for directory in config.get("include_dirs", []):
        include = (ROOT / directory).resolve()
        if not include.is_relative_to(ROOT) or not include.is_dir():
            raise SystemExit("Invalid include directory")
        flags += " -I" + str(include)
    run(make + ["M=" + str(module), "KCFLAGS=" + flags, "KBUILD_EXTRA_SYMBOLS=" + str(symvers),
                "modules"], "module-build.log")
    candidate = module / (a.module + ".ko")
    actual = versions(candidate, "--show-modversions")
    omitted = set(config.get("omitted_imports", []))
    if not omitted <= set(imports):
        raise SystemExit("Invalid omitted import")
    expected_imports = {n: c for n, c in imports.items() if n not in omitted}
    expected_imports.update({n: found[n]["crc"] for n in config["extra_imports"]})
    expected_imports.update({n: c for n, c in provider_versions.items() if n not in omitted})
    if actual != expected_imports:
        raise SystemExit("Unexpected candidate import set")
    actual_exports = versions(candidate, "--show-exports")
    stock_exports = versions(a.stock, "--show-exports")
    exports_match = actual_exports == stock_exports
    if not exports_match and not config.get("allow_export_mismatch"):
        raise SystemExit("Export CRC mismatch")
    runtime_options = ["--codetag-lines", "--named-bss"]
    if config.get("anonymous_rodata_map"):
        mapping = (ROOT / config["anonymous_rodata_map"]).resolve()
        if not mapping.is_relative_to(ROOT) or not mapping.is_file():
            raise SystemExit("Invalid anonymous rodata map")
        runtime_options += ["--anonymous-rodata-map", str(mapping)]
    if config.get("rodata_suffix_bytes"):
        size = config["rodata_suffix_bytes"]
        if not isinstance(size, int) or size < 0:
            raise SystemExit("Invalid rodata suffix size")
        runtime_options += ["--rodata-suffix-bytes", str(size)]
    if config.get("symbol_map"):
        symbol_map = (ROOT / config["symbol_map"]).resolve()
        if not symbol_map.is_relative_to(ROOT) or not symbol_map.is_file():
            raise SystemExit("Invalid runtime symbol map")
        runtime_options += ["--symbol-map", str(symbol_map)]
    for label, script, extra in (
        ("functions", "compare_ledtrig_functions.py", []),
        ("runtime", "compare_module_runtime.py", runtime_options),
    ):
        with (out / (label + ".json")).open("w") as stream:
            subprocess.run([str(a.test_python), str(ROOT / "tools" / script), "--stock", str(a.stock),
                            "--candidate", str(candidate), *extra], stdout=stream, check=True)
    functions = json.loads((out / "functions.json").read_text())
    runtime = json.loads((out / "runtime.json").read_text())
    runtime_match = runtime["object_normalized_match"]
    if config.get("runtime_symbol_order"):
        with (out / "symbol-order-runtime.json").open("w") as stream:
            subprocess.run([str(a.test_python), str(ROOT / "tools/compare_symbol_order_runtime.py"),
                            "--stock", str(a.stock), "--candidate", str(candidate)],
                           stdout=stream, check=True)
        runtime_match = json.loads((out / "symbol-order-runtime.json").read_text())["match"]
    matches = sum(bool(v["stock"] and v["candidate"] and v["direct_external_branches_match"]
                       and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"]) for v in functions.values())
    report = {"stock_sha256": sha(a.stock), "candidate_sha256": sha(candidate),
              "kernel_source_imports": len(set(imports) - set(imports_from_sources) - omitted), "additional_imports": config["extra_imports"],
              "export_versions_match": exports_match, "matching_raw_functions": matches,
              "function_count": len(functions), "normalized_runtime_match": runtime_match,
              "state": "partial_diagnostic", "device_test": False,
              "scope": config["scope"]}
    if config.get("runtime_symbol_order"):
        report["runtime_comparison_method"] = "symbol_order"
        report["original_runtime_comparison_match"] = runtime["object_normalized_match"]
    if compiler:
        report["compiler"] = compiler
    if a.prepared_kernel:
        report["prepared_kernel"] = "NX809J config 693d913d; audited objects rebuilt"
    if kernel_export_owners:
        report["kernel_object_module_owners"] = kernel_export_owners
    if not (provider_name or type_provider or source_providers or boot_providers):
        report["provider_counts"] = {"source_built_kernel": report["kernel_source_imports"]}
    if provider_name:
        report["source_provider"] = provider_name
        report["source_provider_imports"] = provider_imports
    if type_provider:
        report["type_provider"] = type_provider
        report["type_provider_imports"] = provider_imports
        report["provider_counts"] = {"source_built_kernel": report["kernel_source_imports"],
                                     "source_type_probe_and_stock_provider": len(provider_imports)}
        report["versions_match"] = True
        report["exports_match"] = exports_match
    if config.get("kcfi_symbols"):
        command = [str(a.test_python), str(ROOT / "tools/check_zte_misc_kcfi.py"),
                   "--stock", str(a.stock), "--candidate", str(candidate)]
        for symbol in config["kcfi_symbols"]:
            command += ["--symbol", symbol]
        with (out / "kcfi.json").open("w") as stream:
            subprocess.run(command, stdout=stream, check=True)
        report["kcfi"] = json.loads((out / "kcfi.json").read_text())
    data_exports = config.get("data_exports", [])
    if data_exports:
        if not set(data_exports) <= set(stock_exports):
            raise SystemExit("Unknown data export")
        verified = [name for name, value in functions.items()
                    if value["stock"] and value["candidate"]
                    and value["direct_external_branches_match"]
                    and value["stock"]["raw_sha256"] == value["candidate"]["raw_sha256"]]
        command = [str(a.test_python), str(ROOT / "tools/check_module_data_exports.py"),
                   "--stock", str(a.stock), "--candidate", str(candidate),
                   "--object", *data_exports, "--verified-function", *verified,
                   "--verified-import", *sorted(actual)]
        with (out / "data-exports.json").open("w") as stream:
            subprocess.run(command, stdout=stream, check=True)
        report["verified_data_exports"] = json.loads((out / "data-exports.json").read_text())
    if config.get("verify_dependencies"):
        def depends(path):
            value = subprocess.check_output(["modinfo", "-F", "depends", str(path)], text=True).strip()
            return set(filter(None, value.split(",")))
        if depends(a.stock) != depends(candidate):
            raise SystemExit("Module dependency mismatch")
        report["dependencies_match"] = True
    if source_providers or boot_providers:
        report["source_providers"] = source_providers
        if boot_providers:
            report["boot_source_providers"] = boot_providers
            provider_states.update({name: "partial_diagnostic" for name in boot_providers})
        report["module_provider_states"] = provider_states
        report["provider_counts"] = {"source_built_kernel": report["kernel_source_imports"],
                                     "source_built_module_export": len(provider_versions)}
        report["source_provider_imports"] = {n: {"crc": c, "owner": provider_symbols[n]}
                                             for n, c in sorted(provider_versions.items()) if n not in omitted}
        report["unused_validated_provider_exports"] = sorted(set(provider_versions) & omitted)
    if config.get("report_exports") or config.get("allow_export_mismatch"):
        report["stock_exports"] = stock_exports
        report["generated_exports"] = actual_exports
        report["matching_export_count"] = sum(actual_exports.get(n) == c for n, c in stock_exports.items())
    if omitted:
        report["stock_import_count"] = len(imports)
        report["omitted_stock_imports"] = sorted(omitted)
    if "expected_extra_exports" in config:
        extra_exports = set(actual_exports) - set(stock_exports)
        if extra_exports != set(config["expected_extra_exports"]):
            raise SystemExit("Unexpected additional exports")
        report["additional_exports"] = {n: actual_exports[n] for n in sorted(extra_exports)}
    if "expected_export_matches" in config:
        if sum(actual_exports.get(n) == c for n, c in stock_exports.items()) != config["expected_export_matches"]:
            raise SystemExit("Unexpected number of matching export CRCs")
    if config.get("emulation_tool"):
        subprocess.run([str(a.test_python), str(ROOT / "tools" / config["emulation_tool"]),
                        "--stock", str(a.stock), "--candidate", str(candidate),
                        "--output", str(out / "emulation.json")],
                       stdout=subprocess.DEVNULL, check=True)
        emulation = json.loads((out / "emulation.json").read_text())
        report["emulation_cases"] = emulation["cases"]
        report["emulation_differences"] = len(emulation["differences"])
    if config.get("emulation_tools"):
        results = {}
        for label, tool in config["emulation_tools"].items():
            if not re.fullmatch(r"[a-z0-9_-]+", label) or not re.fullmatch(r"[a-z0-9_]+\.py", tool):
                raise SystemExit("Invalid emulation tool")
            output = out / ("emulation-" + label + ".json")
            subprocess.run([str(a.test_python), str(ROOT / "tools" / tool),
                            "--stock", str(a.stock), "--candidate", str(candidate),
                            "--output", str(output)], stdout=subprocess.DEVNULL, check=True)
            result = json.loads(output.read_text())
            results[label] = {"cases": result["cases"], "differences": len(result["differences"])}
        report["emulation_results"] = results
    if config.get("lifecycle_tool"):
        with (out / "lifecycle.json").open("w") as stream:
            subprocess.run([str(a.test_python), str(ROOT / "tools" / config["lifecycle_tool"]),
                            "--stock", str(a.stock), "--candidate", str(candidate)],
                           stdout=stream, check=True)
        lifecycle = json.loads((out / "lifecycle.json").read_text())
        report["lifecycle_cases"] = lifecycle["cases_checked"]
        report["lifecycle_intentional_differences"] = sum(
            "intentional_difference" in item for item in lifecycle["results"])
    if config.get("zlog_consumer_audit"):
        with (out / "audit.json").open("w") as stream:
            subprocess.run([str(a.test_python), str(ROOT / "tools/audit_zlog_consumers.py"),
                            "--directory", str(a.stock.resolve().parent), "--stock", str(a.stock),
                            "--candidate", str(candidate), "--objdump", "llvm-objdump"],
                           stdout=stream, check=True)
        report["consumer_kcfi_audit_passed"] = True
    if config.get("require_source_match"):
        if (omitted or config["extra_imports"] or provider_name or type_provider or boot_providers
                or any(state != "offline_source_match" for state in provider_states.values())
                or len(provider_states) != len(source_providers)
                or matches != len(functions) or (not functions and not data_exports)
                or not runtime_match
                or not exports_match or not report.get("dependencies_match")
                or set(report.get("kcfi", {})) & set(data_exports)
                or (set(report.get("kcfi", {})) | set(data_exports)) != set(stock_exports)
                or not all(v["match"] for v in report.get("kcfi", {}).values())):
            raise SystemExit("Strict source match requirements not met")
        report.update(state="offline_source_match", versions_match=True, exports_match=True, signed=False)
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    if a.provider_cache and (report["state"] == "offline_source_match"
                             or (config.get("allow_partial_cache") and not config.get("require_source_match")
                                 and report["state"] == "partial_diagnostic")):
        certificate = {"session": cache_session, "fingerprint": fingerprint,
                       "report_sha256": sha(out / "report.json"),
                       "candidate_sha256": sha(candidate)}
        (out / "cache-certificate.json").write_text(json.dumps(certificate, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
