#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build the reboot candidate with source-generated kernel and candidate provider CRCs."""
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
STOCK_SHA = "1e5b8e9e91f304236802d52a316570f6649b8f504b58558b28909d48c62d910f"
Q6_SHA = "b97747c2b497eff96d1f1accdc61e095a3d706ee56adc745c004c3930d121c65"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    lines = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc for crc, name in (line.split()[:2] for line in lines.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock-dir", "test-python", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--rebuilt-q6", action="store_true", help="Build Q6V5 with source-matched ZLOG")
    p.add_argument("--boot-manifest", type=Path)
    a = p.parse_args()
    if a.rebuilt_q6 and not a.boot_manifest:
        p.error("--rebuilt-q6 requires --boot-manifest")
    out = a.output.resolve()
    stock = a.stock_dir / "zte_reboot_ext.ko"
    if sha(stock) != STOCK_SHA or sha(a.stock_dir / "qcom_q6v5.ko") != Q6_SHA:
        raise SystemExit("Stock module hash mismatch")
    imports = versions(stock, "--show-modversions")
    providers = json.loads((ROOT / "references/nx809j-zte-reboot-ext/kernel-providers.json").read_text())
    for entry in providers:
        if sha(a.kernel_source / entry["kernel_path"]) != entry["sha256"]:
            raise SystemExit("Kernel source hash mismatch: " + entry["kernel_path"])
    q6_sources = json.loads((ROOT / "references/nx809j-qcom-q6v5-oneplus/sources.json").read_text())
    for entry in q6_sources:
        if sha(ROOT / entry["path"]) != entry["local_sha256"]:
            raise SystemExit("q6v5 source hash mismatch: " + entry["path"])
    out.mkdir()
    kernel_out = out / "kernel-out"
    shutil.copytree(a.kernel_out, kernel_out, symlinks=True)
    make = ["make", "-C", str(a.kernel_source.resolve()), "O=" + str(kernel_out),
            "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
            "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES="]
    targets = [str(Path(e["kernel_path"]).with_suffix(".o")) for e in providers]
    with (out / "kernel-build.log").open("w") as log:
        subprocess.run(make + ["-j1", *targets], stdout=log, stderr=subprocess.STDOUT, check=True)
    crcs = {}
    for entry in providers:
        obj = kernel_out / Path(entry["kernel_path"]).with_suffix(".o")
        cmd = obj.with_name("." + obj.name + ".cmd").read_text()
        generated = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", cmd, re.M))
        for name, crc in entry["symbols"].items():
            if generated.get(name) != crc or imports.get(name) != crc:
                raise SystemExit(f"Kernel CRC mismatch: {name}: {generated.get(name)} vs {crc}")
            crcs[name] = crc
    if set(crcs) | {"get_ss_panic_buf_byte"} != set(imports):
        raise SystemExit("Import coverage mismatch")
    q6_stock = a.stock_dir / "qcom_q6v5.ko"
    if a.rebuilt_q6:
        with (out / "q6v5-build.log").open("w") as log:
            subprocess.run([str(a.test_python), str(ROOT / "tools/build_qcom_q6v5_source_abi.py"),
                            "--rebuilt-zlog", "--kernel-source", str(a.kernel_source.resolve()),
                            "--kernel-out", str(kernel_out), "--stock-dir", str(a.stock_dir.resolve()),
                            "--boot-manifest", str(a.boot_manifest.resolve()),
                            "--test-python", str(a.test_python), "--output", str(out / "q6v5")],
                           stdout=log, stderr=subprocess.STDOUT, check=True)
        q6_module = out / "q6v5/q6/qcom_q6v5.ko"
    else:
        # Historical diagnostic provider, retained for reproducibility.
        q6_symvers = out / "q6v5-diagnostic.symvers"
        q6_symvers.write_text("".join(f"{crc}\t{name}\tvmlinux\tEXPORT_SYMBOL\t\n"
                                      for name, crc in versions(q6_stock, "--show-modversions").items()))
        env = os.environ.copy()
        env.update(KERNEL_SOURCE=str(a.kernel_source.resolve()), KERNEL_OUT=str(kernel_out),
                   SYMVERS=str(q6_symvers), STOCK=str(q6_stock.resolve()),
                   PROVIDERS=str(a.stock_dir.resolve()), OUT=str(out / "q6v5"),
                   TEST_PYTHON=str(a.test_python.absolute()))
        with (out / "q6v5-build.log").open("w") as log:
            subprocess.run(["bash", str(ROOT / "tools/build_qcom_q6v5_oneplus_trial.sh")],
                           env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
        q6_module = out / "q6v5/module/qcom_q6v5.ko"
    q6_exports = versions(q6_module, "--show-exports")
    if q6_exports.get("get_ss_panic_buf_byte") != imports["get_ss_panic_buf_byte"]:
        raise SystemExit("Candidate q6v5 export CRC mismatch")
    symvers = out / "providers.symvers"
    symvers.write_text("".join(f"{crc}\t{name}\tvmlinux\tEXPORT_SYMBOL\t\n"
                               for name, crc in crcs.items()) +
                        f"{q6_exports['get_ss_panic_buf_byte']}\tget_ss_panic_buf_byte\tqcom_q6v5\tEXPORT_SYMBOL\t\n")
    module = out / "module"
    module.mkdir()
    for name in ("Makefile", "zte_reboot_ext.c"):
        shutil.copyfile(ROOT / "drivers/zte_reboot_ext" / name, module / name)
    prefix = "../vendor/qcom/opensource/zte-drivers/zte_reboot_ext"
    with (out / "module-build.log").open("w") as log:
        subprocess.run(make + ["M=" + str(module),
                       f"KCFLAGS=-fmacro-prefix-map={module}={prefix} -fdebug-prefix-map={module}={prefix}",
                       "KBUILD_EXTRA_SYMBOLS=" + str(symvers), "modules"],
                       stdout=log, stderr=subprocess.STDOUT, check=True)
    candidate = module / "zte_reboot_ext.ko"
    if versions(candidate, "--show-modversions") != imports:
        raise SystemExit("Candidate import versions differ")
    for label, script, extra in [
        ("functions", "compare_ledtrig_functions.py", []),
        ("runtime", "compare_module_runtime.py", ["--codetag-lines", "--named-bss"]),
        ("versions", "compare_module_versions.py", []),
        ("metadata", "compare_module_metadata.py", []),
    ]:
        result = subprocess.check_output([sys.executable, str(ROOT / "tools" / script),
                                          "--stock", str(stock), "--candidate", str(candidate), *extra], text=True)
        (out / (label + ".json")).write_text(result)
    functions = json.loads((out / "functions.json").read_text())
    runtime = json.loads((out / "runtime.json").read_text())
    matching = sum(bool(x["stock"] and x["candidate"] and x["direct_external_branches_match"] and
                        x["stock"]["raw_sha256"] == x["candidate"]["raw_sha256"]) for x in functions.values())
    report = {"stock_sha256": sha(stock), "candidate_sha256": sha(candidate),
              "kernel_source_imports": crcs,
              "candidate_provider": {"module": "qcom_q6v5", "sha256": sha(q6_module),
                                     "source_sha256": sha(ROOT / ("variants/abi-rebuilt/qcom_q6v5/qcom_q6v5.c"
                                                       if a.rebuilt_q6 else "drivers/qcom-q6v5-oneplus-trial/qcom_q6v5.c")),
                                     "export": {"get_ss_panic_buf_byte": q6_exports["get_ss_panic_buf_byte"]}},
              "import_versions_match": True, "matching_raw_functions": matching,
              "function_count": len(functions), "normalized_runtime_match": runtime["object_normalized_match"],
              "state": "partial_diagnostic", "device_test": False,
              "scope": ("Kernel and Q6V5 export CRCs are source-built. Q6V5 uses the source-matched ZLOG provider; "
                        "its other providers remain partial." if a.rebuilt_q6 else
                        "Kernel CRCs are source-built. The qcom_q6v5 provider remains partial and uses diagnostic dependency CRCs.")}
    if a.rebuilt_q6:
        report["candidate_provider"]["source_reference"] = "nx809j-qcom-q6v5-zlog-rebuilt"
        report["candidate_provider"]["zlog_export_metadata_bridge"] = False
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "kernel_source_imports"}, sort_keys=True))


if __name__ == "__main__":
    main()
