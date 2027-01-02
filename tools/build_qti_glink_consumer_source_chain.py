#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build a GLINK consumer against source-generated PMIC exports for offline comparison."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
CONSUMERS = {"adc": ("qti-glink-adc", "qti-glink-adc"),
             "pmic-debug": ("pmic-glink-debug", "pmic-glink-debug"),
             "battery-debug": ("qti-battery-debug", "qti_battery_debug"),
             "charger": ("charger-ulog-glink", "charger-ulog-glink"),
             "ucsi": ("ucsi-qti-glink", "ucsi_qti_glink"),
             "altmode": ("altmode-glink", "altmode-glink")}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def versions(path, option):
    lines = subprocess.check_output(["modprobe", option, str(path)], text=True).splitlines()
    return {name: crc for crc, name in (line.split() for line in lines)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--consumer", choices=CONSUMERS, default="adc")
    parser.add_argument("--pmic-reference", default="nx809j-qti-pmic-glink-source-review")
    for name in ("kernel-source", "kernel-out", "stock-directory", "provider-cache", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    reference, module_name = CONSUMERS[args.consumer]
    ref = ROOT / ("references/nx809j-" + reference + "-source-review")
    kernel, base, stock, cache, out = (getattr(args, n).resolve() for n in
                                       ("kernel_source", "kernel_out", "stock_directory",
                                        "provider_cache", "output"))
    inputs = read(ref / "inputs.json")
    adc_stock = stock / (module_name + ".ko")
    pmic_stock = stock / "qti_pmic_glink.ko"
    if sha(adc_stock) != inputs["stock_sha256"] or sha(pmic_stock) != inputs["provider_stock_sha256"]:
        raise SystemExit("Unexpected stock module")
    sources, providers = read(ref / "sources.json"), read(ref / "kernel-providers.json")
    for item in sources:
        if sha(ROOT / item["path"]) != item["sha256"]:
            raise SystemExit("Source hash mismatch: " + item["path"])
    for item in providers:
        if sha(kernel / item["kernel_path"]) != item["sha256"]:
            raise SystemExit("Kernel source hash mismatch: " + item["kernel_path"])
    out.mkdir()

    def run(command, log):
        with (out / log).open("w") as stream:
            subprocess.run(list(map(str, command)), stdout=stream, stderr=subprocess.STDOUT, check=True)

    run([os.sys.executable, ROOT / "tools/build_source_diagnostic.py",
         "--kernel-source", kernel, "--kernel-out", base, "--stock", pmic_stock,
         "--test-python", os.sys.executable, "--output", out / "pmic", "--module", "qti_pmic_glink",
         "--reference", args.pmic_reference, "--provider-directory", stock,
         "--provider-cache", cache, "--prepared-kernel"], "pmic-build.log")
    pmic = out / "pmic/module/qti_pmic_glink.ko"
    kernel_out = out / "pmic/kernel-out"
    original = versions(adc_stock, "--show-modversions")
    pmic_exports = versions(pmic, "--show-exports")
    owned = inputs["provider_symbols"]
    if not all(n in pmic_exports for n in owned):
        raise SystemExit("Missing PMIC source export")
    extra_symvers = []
    if args.consumer in ("charger", "ucsi", "altmode"):
        # Validate the cached source build using the same checks as the build
        # driver. Its exports include the logging functions used here.
        from build_source_diagnostic import cache_fingerprint
        ipc = cache / "qcom_ipc_logging"
        ipc_module = ipc / "module/qcom_ipc_logging.ko"
        certificate = read(ipc / "cache-certificate.json")
        compiler = subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]
        fingerprint = cache_fingerprint("nx809j-qcom-ipc-logging-source-abi",
                                        stock / "qcom_ipc_logging.ko", kernel, base, compiler)
        if (certificate["session"] != os.environ["NX809J_PROVIDER_CACHE_SESSION"]
                or certificate["fingerprint"] != fingerprint
                or certificate["report_sha256"] != sha(ipc / "report.json")
                or certificate["candidate_sha256"] != sha(ipc_module)
                or read(ipc / "report.json")["state"] != "offline_source_match"):
            raise SystemExit("Invalid IPC logging source cache")
        ipc_exports = versions(ipc_module, "--show-exports")
        if not all(n in ipc_exports for n in inputs["ipc_symbols"]):
            raise SystemExit("Missing IPC logging source export")
        extra_symvers.append(ipc / "module/Module.symvers")
    targets = []
    for entry in providers:
        obj = kernel_out / Path(entry["kernel_path"]).with_suffix(".o")
        for path in (obj, obj.with_name("." + obj.name + ".cmd")):
            if not path.resolve().is_relative_to(kernel_out.resolve()):
                raise SystemExit("Object outside private kernel output")
            path.unlink(missing_ok=True)
        targets.append(str(Path(entry["kernel_path"]).with_suffix(".o")))
    make = ["make", "-s", "-C", kernel, "O=" + str(kernel_out), "ARCH=arm64", "LLVM=1",
            "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
            "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES="]
    run(make + ["-j1", *targets], "kernel-build.log")
    generated = {}
    for entry in providers:
        obj = kernel_out / Path(entry["kernel_path"]).with_suffix(".o")
        command = obj.with_name("." + obj.name + ".cmd").read_text()
        crcs = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", command, re.M))
        for name, expected in entry["symbols"].items():
            if crcs.get(name) != expected or original.get(name) != expected:
                raise SystemExit("Source-generated kernel CRC mismatch: " + name)
            generated[name] = crcs[name]
    ipc_owned = set(inputs.get("ipc_symbols", []))
    if ((set(generated) | set(owned) | ipc_owned) != set(original)
            or set(generated) & (set(owned) | ipc_owned) or set(owned) & ipc_owned):
        raise SystemExit("Import coverage mismatch")
    # Read export kind and namespace from the compiled kernel objects via modpost.
    kernel_report = {"symbols": {}}
    for entry in providers:
        for name, crc in entry["symbols"].items():
            kernel_report["symbols"][name] = {"status": "match", "providers": [{
                "target": str(Path(entry["kernel_path"]).with_suffix(".o")),
                "source": entry["kernel_path"], "sha256": entry["sha256"], "crc": crc}]}
    report_path, extra, symvers = out / "kernel-report.json", out / "extra.json", out / "kernel.symvers"
    report_path.write_text(json.dumps(kernel_report))
    extra.write_text("[]")
    run([os.sys.executable, ROOT / "tools/build_source_kernel_symvers.py", "--kernel", kernel,
         "--build", kernel_out, "--report", report_path, "--extra", extra, "--stock", adc_stock,
         "--output", symvers], "kernel-modpost.log")
    pmic_symvers = out / "pmic/module/Module.symvers"
    for attempt in (1, 2):
        module = out / f"adc-{attempt}"
        module.mkdir()
        for item in sources:
            dest = module / item["target"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / item["path"], dest)
        prefix = ("../soc-repo/drivers/usb/typec/ucsi" if args.consumer == "ucsi" else
                  "../vendor/drivers/soc/qcom" if args.consumer == "charger" else
                  "../soc-repo/drivers/iio/adc" if args.consumer == "adc" else "../soc-repo/drivers/soc/qcom")
        flags = (f"-fmacro-prefix-map={module}={prefix} -fdebug-prefix-map={module}={prefix} "
                 f"-fdebug-prefix-map={kernel_out}=../nx809j-kernel-out "
                 f"-I{module}/include -DCONFIG_QTI_PMIC_GLINK=1"
                 + (" -DCONFIG_IPC_LOGGING=1" if args.consumer in ("charger", "ucsi", "altmode") else "")
                 + (" -DCONFIG_UCSI_QTI_GLINK=1" if args.consumer == "ucsi" else "")
                 + (" -DCONFIG_QTI_ALTMODE_GLINK=1" if args.consumer == "altmode" else ""))
        run(make + ["M=" + str(module), "KCFLAGS=" + flags,
                    "KBUILD_EXTRA_SYMBOLS=" + " ".join(map(str, [symvers, pmic_symvers, *extra_symvers])), "modules"],
            f"adc-build-{attempt}.log")
    candidate = out / "adc-1" / (module_name + ".ko")
    if candidate.read_bytes() != (out / "adc-2" / (module_name + ".ko")).read_bytes():
        raise SystemExit("Independent ADC builds differ")
    actual = versions(candidate, "--show-modversions")
    expected = {**generated, **{n: pmic_exports[n] for n in owned}}
    if args.consumer in ("charger", "ucsi", "altmode"):
        expected.update({n: ipc_exports[n] for n in inputs["ipc_symbols"]})
    if actual != expected:
        raise SystemExit("Linked imports do not match source-generated versions")
    for label, script, extra in (
        ("functions", "compare_ledtrig_functions.py", []),
        ("runtime", "compare_module_runtime.py", ["--codetag-lines", "--named-bss"]),
    ):
        run([os.sys.executable, ROOT / "tools" / script, "--stock", adc_stock,
             "--candidate", candidate, *extra], label + ".json")
    if args.consumer == "adc":
        run([os.sys.executable, ROOT / "tools/test_qti_glink_adc_emulation.py", "--stock", adc_stock,
             "--candidate", candidate], "emulation.json")
    if args.consumer == "altmode":
        run([os.sys.executable, ROOT / "tools/test_altmode_glink_arm64.py", "--stock", adc_stock,
             "--candidate", candidate], "emulation.json")
    funcs, runtime = read(out / "functions.json"), read(out / "runtime.json")
    mismatches = {n: {"stock": original[n], "source": c} for n, c in actual.items() if original[n] != c}
    def dependencies(path):
        value = subprocess.check_output(["modinfo", "-F", "depends", str(path)], text=True).strip()
        return set(filter(None, value.split(",")))
    if dependencies(candidate) != dependencies(adc_stock):
        raise SystemExit("Module dependencies differ")
    report = {"stock_sha256": sha(adc_stock), "candidate_sha256": sha(candidate),
              "provider_sha256": sha(pmic), "identical_clean_builds": True,
              "dependencies_match": True,
              "source_kernel_imports": len(generated), "source_provider_imports": len(owned),
              "import_crc_differences": mismatches, "function_count": len(funcs),
              "matching_raw_functions": sum(bool(v["stock"] and v["candidate"] and
                  v["direct_external_branches_match"] and
                  v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"]) for v in funcs.values()),
              "normalized_runtime_match": runtime["object_normalized_match"],
              "state": "partial_diagnostic", "device_test": False,
              "scope": "Linked to source-generated PMIC exports. Registration CRC and transitive providers remain unresolved."}
    if args.consumer in ("charger", "ucsi", "altmode"):
        report.update(ipc_provider_sha256=sha(ipc_module), source_ipc_imports=len(ipc_owned))
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
