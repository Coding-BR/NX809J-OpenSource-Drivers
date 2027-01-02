#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Link the Goodix-derived ZTE candidate using source-generated provider CRCs."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "references/nx809j-zte-fingerprint-source-providers/plan.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    p = subprocess.run(["modprobe", option, str(path)], capture_output=True, text=True)
    if p.returncode and not (not p.stdout and "No data available" in p.stderr):
        raise RuntimeError(p.stderr)
    return {n: c for c, n in (line.split() for line in p.stdout.splitlines())}


def vermagic(path):
    return subprocess.check_output(["modinfo", "-F", "vermagic", str(path)], text=True).strip()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock-dir", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--test-python", type=Path, default=Path(sys.executable))
    a = p.parse_args()
    kernel, prepared, stock, out = (x.resolve() for x in
        (a.kernel_source, a.kernel_out, a.stock_dir, a.output))
    # Preserve virtual-environment symlinks so installed test dependencies remain available.
    python = str(a.test_python.absolute())
    plan = json.loads(PLAN.read_text())
    original = stock / "zte_fingerprint.ko"
    if (out.exists() or any(c in str(out) for c in " ()") or
            sha(original) != plan["stock_sha256"] or
            sha(prepared / ".config") != plan["kernel_config_sha256"]):
        p.error("Use a new output path and the pinned stock module and kernel configuration")
    for entry in plan["kernel_sources"]:
        for key in ("source", "target"):
            path = Path(entry[key])
            if path.is_absolute() or ".." in path.parts:
                p.error("Invalid kernel path")
        if sha(kernel / entry["source"]) != entry["sha256"]:
            p.error("Kernel source changed: " + entry["source"])
    out.mkdir()
    def run(cmd, log):
        with (out / log).open("w") as stream:
            subprocess.run([str(x) for x in cmd], stdout=stream, stderr=subprocess.STDOUT, check=True)
    def tool(name, args, log):
        run([python, ROOT / "tools" / (name + ".py"), *args], log)

    tool("verify_fp_goodix_sources", [], "verify-sources.log")
    build = out / "kernel-out"
    shutil.copytree(prepared, build, symlinks=True)
    for entry in plan["kernel_sources"]:
        obj = build / entry["target"]
        for path in (obj, obj.with_name("." + obj.name + ".cmd")):
            if not path.resolve().is_relative_to(build):
                p.error("Kernel output resolves outside the private copy")
            path.unlink(missing_ok=True)
    make = ["make", "-s", "-C", kernel, "O=" + str(build), "ARCH=arm64", "LLVM=1",
            "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
            "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=", "KBUILD_NOCMDDEP=1", "-j1"]
    run(make + [e["target"] for e in plan["kernel_sources"]], "kernel-build.log")
    generated = {}
    for entry in plan["kernel_sources"]:
        obj = build / entry["target"]
        cmd = obj.with_name("." + obj.name + ".cmd").read_text(errors="replace")
        symbols = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", cmd, re.M))
        for name, expected in entry["symbols"].items():
            if symbols.get(name) != expected or name in generated:
                p.error("Source-generated kernel CRC differs: " + name)
            generated[name] = symbols[name]
    kernel_count = len(generated)
    owners = {name: "vmlinux" for name in generated}
    provider_info = {}
    for module, expected in plan["module_symbols"].items():
        dest = out / ("provider-" + module)
        reference = {"zlog_common": "nx809j-zlog-common-abi-rebuilt",
                     "panel_event_notifier": "nx809j-panel-event-notifier-source-abi"}[module]
        cmd = [python, ROOT / "tools/build_source_diagnostic.py", "--module", module,
               "--reference", reference, "--kernel-source", kernel, "--kernel-out", prepared,
               "--stock", stock / (module + ".ko"), "--test-python", python, "--output", dest]
        if module == "zlog_common":
            cmd += ["--provider-stock", stock / "zlog_exception.ko"]
        run(cmd, "provider-" + module + ".log")
        ko = dest / "module" / (module + ".ko")
        exports = versions(ko, "--show-exports")
        for name, crc in expected.items():
            if name in generated or exports.get(name) != crc:
                p.error("Source-generated module CRC differs: " + name)
            generated[name], owners[name] = exports[name], module
        provider_info[module] = {"sha256": sha(ko),
                                "state": json.loads((dest / "report.json").read_text())["state"]}
    expected_imports = versions(original, "--show-modversions")
    if generated != expected_imports:
        p.error("Source-generated CRC set differs from the stock import set")
    symvers = out / "source-providers.symvers"
    symvers.write_text("".join(f"{crc}\t{name}\t{owners[name]}\tEXPORT_SYMBOL\t\n"
                              for name, crc in sorted(generated.items())))
    # Reproduce the archived module's release through Kbuild's generated headers.
    # The original kernel configuration and symbol CRCs remain unchanged.
    stock_vermagic = vermagic(original)
    release = stock_vermagic.split()[0]
    if not re.fullmatch(r"[A-Za-z0-9._+~-]+", release):
        p.error("Unexpected release in stock vermagic")
    run(make + ["KERNELRELEASE=" + release, "prepare"], "prepare-release.log")
    if ((build / "include/config/kernel.release").read_text().strip() != release or
            sha(build / ".config") != plan["kernel_config_sha256"]):
        p.error("Kbuild release or kernel configuration differs")
    builds = []
    for run_name in ("first", "second"):
        dest = out / run_name
        dest.mkdir()
        for name in ("fp_goodix_core.c", "fp_goodix_netlink.c", "fp_goodix_platform.c",
                     "fp_goodix_internal.h", "panel_event_notifier.h"):
            data = (ROOT / "drivers/fp_goodix" / name).read_bytes()
            (dest / name).write_bytes(data.replace(b'"fp_goodix:', b'"zte_fingerprint:'))
        (dest / "Makefile").write_text(
            "obj-m += zte_fingerprint.o\n"
            "zte_fingerprint-y := fp_goodix_core.o fp_goodix_netlink.o fp_goodix_platform.o\n"
            "ccflags-y += -DCONFIG_QCOM_PANEL_EVENT_NOTIFIER=1\n")
        flags = f"-fmacro-prefix-map={dest}=/nx809j/fingerprint -fdebug-prefix-map={dest}=/nx809j/fingerprint"
        run(make + ["KERNELRELEASE=" + release, "M=" + str(dest), "KCFLAGS=" + flags,
                    "KBUILD_EXTRA_SYMBOLS=" + str(symvers), "modules"], run_name + "-build.log")
        ko = dest / "zte_fingerprint.ko"
        if versions(ko, "--show-modversions") != expected_imports:
            p.error("Linked import versions differ")
        if vermagic(ko) != stock_vermagic:
            p.error("Linked vermagic differs from stock")
        builds.append(ko)
    first = builds[0]
    results = {}
    for tool_name in ("compare_ledtrig_functions", "compare_fp_goodix_kcfi",
                      "compare_module_runtime", "test_fp_goodix_offline",
                      "test_zte_fingerprint_open_emulation",
                      "test_zte_fingerprint_ioctl_emulation",
                      "test_zte_fingerprint_parse_emulation",
                      "test_zte_fingerprint_probe_emulation"):
        tool(tool_name, ["--stock", original, "--candidate", first], tool_name + ".json")
        results[tool_name] = json.loads((out / (tool_name + ".json")).read_text())
    funcs = results["compare_ledtrig_functions"]
    common = {n: v for n, v in funcs.items() if v["stock"] and v["candidate"]}
    raw = [n for n, v in common.items() if v["direct_external_branches_match"]
           and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"]]
    kcfi = results["compare_fp_goodix_kcfi"]
    report = {
        "state": "partial_diagnostic", "stock_sha256": sha(original),
        "candidate_sha256": sha(first), "second_candidate_sha256": sha(builds[1]),
        "identical_clean_modules": sha(first) == sha(builds[1]),
        "stock_vermagic": stock_vermagic, "candidate_vermagic": vermagic(first),
        "vermagic_match": vermagic(first) == stock_vermagic,
        "source_kernel_imports": kernel_count, "source_module_imports": len(generated) - kernel_count,
        "import_versions_match": True, "providers": provider_info,
        "function_count": len(common), "matching_raw_functions": len(raw),
        "raw_and_external_matches": raw, "kcfi_tags": len(kcfi["stock"]), "kcfi_match": kcfi["match"],
        "normalized_runtime_match": results["compare_module_runtime"]["object_normalized_match"],
        "selected_emulation": results["test_fp_goodix_offline"],
        "open_emulation": results["test_zte_fingerprint_open_emulation"],
        "ioctl_emulation": results["test_zte_fingerprint_ioctl_emulation"],
        "parse_emulation": results["test_zte_fingerprint_parse_emulation"],
        "probe_emulation": results["test_zte_fingerprint_probe_emulation"],
        "scope": "Source-generated CRCs and linked diagnostics. ZLOG provider and candidate runtime remain partial. No device installation."
    }
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
