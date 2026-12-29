#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build and compare the partial qcom_q6v5 candidate entirely offline."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
STOCK_SHA = "b97747c2b497eff96d1f1accdc61e095a3d706ee56adc745c004c3930d121c65"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    lines = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in lines.splitlines())}


def executable_sections(path):
    from elftools.elf.elffile import ELFFile
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        return {s.name: s.data() for s in elf.iter_sections()
                if s["sh_flags"] & 4 and s["sh_type"] == "SHT_PROGBITS"}


def run_logged(cmd, log, env=None):
    with log.open("w") as stream:
        subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT, env=env, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock-dir", "boot-manifest", "test-python", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--rebuilt-zlog", action="store_true", help="Use source-matched ZLOG and its matching Q6V5 client")
    a = parser.parse_args()
    kernel, stock, out = a.kernel_source.resolve(), a.stock_dir.resolve(), a.output.resolve()
    target = stock / "qcom_q6v5.ko"
    if sha(target) != STOCK_SHA:
        raise SystemExit("Unexpected stock qcom_q6v5")
    imports = versions(target, "--show-modversions")
    manifest = json.loads((ROOT / "references/nx809j-qcom-q6v5-oneplus/kernel-providers.json").read_text())
    for entry in manifest:
        if sha(kernel / entry["kernel_path"]) != entry["sha256"]:
            raise SystemExit("Kernel source hash mismatch: " + entry["kernel_path"])
        if "build_source_sha256" in entry:
            if sha(kernel / Path(entry["build_target"]).with_suffix(".c")) != entry["build_source_sha256"]:
                raise SystemExit("Included source build unit hash mismatch")
    sources = json.loads((ROOT / "references/nx809j-qcom-q6v5-oneplus/sources.json").read_text())
    for entry in sources:
        if sha(ROOT / entry["path"]) != entry["local_sha256"]:
            raise SystemExit("q6v5 source hash mismatch: " + entry["path"])
    for entry in json.loads((ROOT / "references/nx809j-qcom-q6v5-oneplus/module-providers.json").read_text()):
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise SystemExit("Provider source hash mismatch: " + entry["path"])

    if a.rebuilt_zlog:
        for entry in json.loads((ROOT / "references/nx809j-qcom-q6v5-zlog-rebuilt/sources.json").read_text()):
            if sha(ROOT / entry["path"]) != entry["sha256"]:
                raise SystemExit("Rebuilt q6v5 source hash mismatch: " + entry["path"])

    out.mkdir()
    build = out / "kernel-out"
    shutil.copytree(a.kernel_out, build, symlinks=True)
    make = ["make", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
            "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
            "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES="]
    run_logged(make + ["-j1", *dict.fromkeys(e["build_target"] for e in manifest)], out / "kernel-build.log")
    found = {}
    auxiliary = {}
    for entry in manifest:
        obj = build / entry["build_target"]
        cmd = obj.with_name("." + obj.name + ".cmd").read_text()
        generated = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", cmd, re.M))
        for name, crc in entry["symbols"].items():
            if generated.get(name) != crc:
                raise SystemExit("Kernel CRC mismatch: " + name)
            if name in imports:
                if imports[name] != crc:
                    raise SystemExit("Stock import mismatch: " + name)
                found[name] = (crc, "vmlinux")
            else:
                auxiliary[name] = crc

    # Build pinned boot providers for their actual generated export versions.
    config = out / "boot-providers-config.json"
    config.write_text(json.dumps({"module_providers": {
        name: f"references/nx809j-boot-candidates/{name}.json"
        for name in ("qcom_ipc_logging", "qcom_aoss", "smem")}}))
    env = os.environ.copy()
    env["TEST_PYTHON"] = str(a.test_python.absolute())
    run_logged([sys.executable, str(ROOT / "tools/build_module_export_providers.py"),
                "--root", str(ROOT), "--manifest", str(config), "--boot-manifest", str(a.boot_manifest.resolve()),
                "--stock-dir", str(stock), "--kernel-source", str(kernel), "--kernel-out", str(build),
                "--output-dir", str(out / "boot-providers"), "--report", str(out / "boot-providers.json")],
               out / "boot-providers-build.log", env)
    boot = json.loads((out / "boot-providers.json").read_text())
    proofs = {}
    for provider in ("qcom_aoss", "smem"):
        exports = {n: e["compiled_crc"] for n, e in boot[provider]["exports"].items()}
        used = {n: c for n, c in exports.items() if n in imports and n not in found}
        if not used:
            raise SystemExit("No matching exports: " + provider)
        for n, c in used.items():
            if imports[n] != c:
                raise SystemExit("Provider CRC mismatch: " + n)
            found[n] = (c, provider)
        proofs[provider] = {"manifest": boot[provider]["manifest"], "exports_used": used,
                            "implementation_state": boot[provider]["implementation_state"]}

    if not a.rebuilt_zlog:
        # Build the ZLOG exception provider from source as well. Its own cleanup
        # import differs from stock, but its exported write CRC is generated.
        exception = out / "zlog-exception-source"
        run_logged([str(a.test_python), str(ROOT / "tools/build_zlog_exception_source_abi.py"),
                    "--kernel-source", str(kernel), "--kernel-out", str(build),
                    "--stock", str(stock / "zlog_exception.ko"), "--test-python", str(a.test_python),
                    "--output", str(exception)], out / "zlog-exception-source-build.log", env)
        exception_module = exception / "module/zlog_exception.ko"
        exception_crc = versions(exception_module, "--show-exports")["zlog_write_internal"]

    # These three providers are partial reconstructions. Their own imports
    # use stock diagnostic metadata. ZLOG additionally needs its audited
    # experimental export-metadata bridge.
    module_names = ("qcom_sysmon", "rproc_qcom_common")
    if not a.rebuilt_zlog:
        module_names += ("zlog_common",)
    for name in module_names:
        dest = out / name
        shutil.copytree(ROOT / "drivers" / name, dest)
        if name == "qcom_sysmon":
            flags = (f"-fmacro-prefix-map={dest}=../soc-repo/drivers/remoteproc "
                     f"-include {ROOT}/drivers/qmi-helpers/qmi-target.h -DCONFIG_QCOM_SYSMON=1 "
                     "-DCONFIG_RPROC_SYSMON_NOTIF_TIMEOUT=10000 -DCONFIG_RPROC_SYSMON_SHUTDOWN_NOTIF_TIMEOUT=10000")
        elif name == "rproc_qcom_common":
            flags = (f"-fmacro-prefix-map={dest}=../soc-repo/drivers/remoteproc -I{dest}/include -I{dest} "
                     f"-I{kernel} -I{kernel}/drivers/remoteproc "
                     f"-include {dest}/include/linux/remoteproc/qcom_rproc.h "
                     f"-include {dest}/include/linux/rpmsg/qcom_glink.h -include {dest}/include/linux/rpmsg/qcom_smd.h "
                     "-DCONFIG_RPROC_SSR_NOTIF_TIMEOUT=10000 -DCONFIG_QCOM_RPROC_COMMON=1 "
                     "-DCONFIG_RPMSG_QCOM_GLINK=1 -DCONFIG_RPMSG_QCOM_GLINK_SMEM=1 -DCONFIG_RPMSG_QCOM_SMD=1")
        else:
            flags = f"-fmacro-prefix-map={dest}=../soc-repo/drivers/zte"
        original = stock / (name + ".ko")
        diagnostic = versions(original, "--show-modversions")
        owners = {}
        deps = subprocess.check_output(["modinfo", "-F", "depends", str(original)], text=True).strip()
        for dep in filter(None, deps.split(",")):
            owners.update({symbol: dep for symbol in versions(stock / (dep + ".ko"), "--show-exports")})
        if name == "zlog_common":
            diagnostic.update(auxiliary)
            if diagnostic.get("zlog_write_internal") != exception_crc:
                raise SystemExit("ZLOG exception provider CRC mismatch")
            diagnostic["zlog_write_internal"] = exception_crc
        symvers = out / (name + ".symvers")
        symvers.write_text("".join(f"{c}\t{n}\t{owners.get(n, 'vmlinux')}\tEXPORT_SYMBOL\t\n"
                                   for n, c in diagnostic.items()))
        module_make = make + ["M=" + str(dest), "KCFLAGS=" + flags, "KBUILD_EXTRA_SYMBOLS=" + str(symvers)]
        run_logged(module_make + ["modules"], out / (name + "-build.log"))
        candidate = dest / (name + ".ko")
        if name == "zlog_common":
            original_code = executable_sections(candidate)
            audit = out / "zlog-audit.json"
            with audit.open("w") as stream:
                subprocess.run([str(a.test_python), str(ROOT / "tools/audit_zlog_consumers.py"),
                                "--directory", str(stock), "--stock", str(original), "--candidate", str(candidate),
                                "--objdump", "llvm-objdump"], stdout=stream, check=True)
            bridged = out / "zlog-bridged.mod.c"
            with (out / "zlog-bridge.json").open("w") as stream:
                subprocess.run([str(a.test_python), str(ROOT / "tools/prepare_zlog_abi_bridge.py"),
                                "--stock", str(original), "--candidate", str(candidate), "--audit", str(audit),
                                "--mod-c", str(dest / "zlog_common.mod.c"), "--output", str(bridged)],
                               stdout=stream, check=True)
            shutil.copyfile(bridged, dest / "zlog_common.mod.c")
            run_logged(module_make + ["modules"], out / "zlog-bridge-build.log")
            if executable_sections(candidate) != original_code:
                raise SystemExit("ZLOG executable sections changed during metadata bridge")
        expected = versions(original, "--show-exports")
        actual = versions(candidate, "--show-exports")
        if actual != expected:
            raise SystemExit("Provider export CRC mismatch: " + name)
        used = {n: c for n, c in actual.items() if n in imports and n not in found}
        if not used:
            raise SystemExit("No matching exports: " + name)
        for n, c in used.items():
            if imports[n] != c:
                raise SystemExit("Provider CRC mismatch: " + n)
            found[n] = (c, name)
        proofs[name] = {"sha256": sha(candidate), "exports_used": used, "state": "partial_diagnostic",
                        "export_metadata_bridge": name == "zlog_common",
                        "own_imports": "stock diagnostic metadata"}
        if name == "zlog_common":
            proofs[name]["source_built_imports"] = {
                "zlog_write_internal": {"provider": "zlog_exception", "crc": exception_crc,
                                        "sha256": sha(exception_module)}}

    if a.rebuilt_zlog:
        zlog = out / "zlog-source"
        run_logged([str(a.test_python), str(ROOT / "tools/build_source_diagnostic.py"),
                    "--module", "zlog_common", "--reference", "nx809j-zlog-common-abi-rebuilt",
                    "--kernel-source", str(kernel), "--kernel-out", str(build),
                    "--stock", str(stock / "zlog_common.ko"),
                    "--provider-stock", str(stock / "zlog_exception.ko"),
                    "--test-python", str(a.test_python), "--output", str(zlog)],
                   out / "zlog-source-build.log")
        candidate = zlog / "module/zlog_common.ko"
        expected = versions(stock / "zlog_common.ko", "--show-exports")
        actual = versions(candidate, "--show-exports")
        if actual != expected:
            raise SystemExit("Source-built ZLOG export CRC mismatch")
        used = {n: c for n, c in actual.items() if n in imports and n not in found}
        if not used or any(imports[n] != c for n, c in used.items()):
            raise SystemExit("Source-built ZLOG import CRC mismatch")
        for n, c in used.items():
            found[n] = (c, "zlog_common")
        proofs["zlog_common"] = {"sha256": sha(candidate), "exports_used": used,
                                "state": "partial_diagnostic", "export_metadata_bridge": False,
                                "source_reference": "nx809j-zlog-common-abi-rebuilt"}

    if set(found) != set(imports):
        raise SystemExit("Uncovered imports: " + ", ".join(sorted(set(imports) - set(found))))
    symvers = out / "q6-providers.symvers"
    symvers.write_text("".join(f"{c}\t{n}\t{owner}\tEXPORT_SYMBOL\t\n"
                               for n, (c, owner) in sorted(found.items())))
    dest = out / "q6"
    q6_source = ROOT / ("variants/abi-rebuilt/qcom_q6v5" if a.rebuilt_zlog
                        else "drivers/qcom-q6v5-oneplus-trial")
    shutil.copytree(q6_source, dest)
    zlog_include = ROOT / ("variants/abi-rebuilt/zlog_common" if a.rebuilt_zlog else "drivers/zlog_common")
    flags = (f"-fmacro-prefix-map={dest}=../soc-repo/drivers/remoteproc "
             f"-fdebug-prefix-map={dest}=../soc-repo/drivers/remoteproc "
             f"-fdebug-prefix-map={build}=../nx809j-kernel-out -I{dest} "
             f"-I{ROOT}/drivers/q6v5-pas-reconstructed/include -I{kernel} -I{zlog_include} "
             "-DCONFIG_QCOM_SYSMON=1 -DCONFIG_QCOM_AOSS_QMP=1 -Wno-error=macro-redefined")
    run_logged(make + ["M=" + str(dest), "KCFLAGS=" + flags, "KBUILD_EXTRA_SYMBOLS=" + str(symvers), "modules"],
               out / "q6-build.log")
    candidate = dest / "qcom_q6v5.ko"
    if versions(candidate, "--show-modversions") != imports:
        raise SystemExit("Candidate import versions differ")
    if versions(candidate, "--show-exports") != versions(target, "--show-exports"):
        raise SystemExit("Candidate export versions differ")
    def dependencies(path):
        value = subprocess.check_output(["modinfo", "-F", "depends", str(path)], text=True).strip()
        return set(filter(None, value.split(",")))
    if dependencies(candidate) != dependencies(target):
        raise SystemExit("Candidate dependencies differ")
    for label, script, extra in (
        ("functions", "compare_ledtrig_functions.py", []),
        ("runtime", "compare_module_runtime.py", ["--codetag-lines", "--named-bss"]),
        ("emulation", "test_qcom_q6v5_emulation.py", []),
    ):
        with (out / (label + ".json")).open("w") as stream:
            subprocess.run([str(a.test_python), str(ROOT / "tools" / script), "--stock", str(target),
                            "--candidate", str(candidate), *extra], stdout=stream, check=True)
    functions = json.loads((out / "functions.json").read_text())
    matching = sum(bool(v["stock"] and v["candidate"] and v["direct_external_branches_match"]
                        and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"])
                   for v in functions.values())
    runtime = json.loads((out / "runtime.json").read_text())
    emulation = json.loads((out / "emulation.json").read_text())
    report = {"stock_sha256": sha(target), "candidate_sha256": sha(candidate),
              "kernel_source_imports": sum(owner == "vmlinux" for _, owner in found.values()),
              "provider_proofs": proofs, "import_versions_match": True, "export_versions_match": True,
              "dependencies_match": True, "zlog_export_metadata_bridge": not a.rebuilt_zlog,
              "matching_raw_functions": matching, "function_count": len(functions),
              "normalized_runtime_match": runtime["object_normalized_match"],
              "emulation_cases": sum(emulation["cases"].values()), "emulation_differences": emulation["differing_cases"],
              "state": "partial_diagnostic", "device_test": False,
              "scope": ("Kernel and ZLOG CRCs are source-built without export overrides. "
                        "Other module providers remain partial and use diagnostic imports."
                        if a.rebuilt_zlog else
                        "Kernel CRCs are source-built. Module providers remain partial; ZLOG uses an experimental "
                        "export metadata bridge. Three providers still use stock diagnostic metadata for some imports.")}
    if not a.rebuilt_zlog:
        report["zlog_executable_sections_unchanged"] = True
    else:
        report["matching_export_count"] = len(versions(target, "--show-exports"))
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "provider_proofs"}, sort_keys=True))


if __name__ == "__main__":
    main()
