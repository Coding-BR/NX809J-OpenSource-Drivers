#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build and compare mem_buf offline with separately source-built providers."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from assemble_source_module_symvers import module_exports

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-mem-buf"
PORT = ROOT / "drivers/mem_buf"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(args, log):
    with log.open("w") as f:
        subprocess.run([str(x) for x in args], stdout=f, stderr=subprocess.STDOUT, check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "stock", "provider-build", "provider-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    kernel, build, stock, providers, receipt, out = (getattr(a, n).resolve()
        for n in ("kernel", "kernel_out", "stock", "provider_build", "provider_report", "output"))
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output path without spaces or parentheses")
    plan = json.loads((REF / "sources.json").read_text())
    if sha(stock) != plan["stock_sha256"] or sha(PORT / "Kbuild") != plan["kbuild_sha256"]:
        raise SystemExit("Stock or Kbuild hash mismatch")
    for entry in plan["files"]:
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise SystemExit("Source hash mismatch: " + entry["path"])
        if entry.get("repository_path") and sha(ROOT / entry["repository_path"]) != entry["sha256"]:
            raise SystemExit("Reference hash mismatch: " + entry["repository_path"])
        if entry.get("derived_from"):
            origin = entry["derived_from"]
            if sha(ROOT / origin["repository_path"]) != origin["sha256"]:
                raise SystemExit("Derived source origin mismatch: " + origin["repository_path"])
    paths = {"mem_buf_dev": providers / "provider-mem_buf_dev/module/mem_buf_dev.ko",
             "mem_buf_msgq": providers / "module/mem_buf_msgq.ko"}
    logs = {"mem_buf_dev": providers / "provider-mem_buf_dev.log", "mem_buf_msgq": receipt}
    provider_receipts = {}
    for name, path in paths.items():
        report = json.loads(logs[name].read_text())
        stem = name.replace("_", "-")
        pinned = json.loads((ROOT / ("validation/" + stem + "-strict-upgrade-candidate.json")).read_text())
        if (report["candidate_sha256"] != sha(path) or report["state"] != "offline_source_match"
                or not report["normalized_runtime_match"] or report["stock_sha256"] != pinned["stock_sha256"]):
            raise SystemExit("Invalid source-build receipt: " + name)
        exports = {n: c for n, c, _, _ in module_exports(path)}
        if exports != pinned["generated_exports"] or exports != report["generated_exports"]:
            raise SystemExit("Provider export mismatch: " + name)
        provider_receipts[name] = dict(sha256=sha(path), stock_sha256=report["stock_sha256"],
                                       normalized_runtime_match=True, exports=len(exports))
    out.mkdir(parents=True)
    port = out / "candidate"
    shutil.copytree(PORT, port)
    make = ["make", "-j8", "-C", kernel, "O=" + str(build), "ARCH=arm64", "LLVM=1",
            "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
            "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES="]
    run(make + ["M=" + str(port), "mem_buf.o"], out / "candidate-build.log")
    extra = json.loads((REF / "kernel-extra.json").read_text())
    run(make + [x["target"] for x in extra], out / "kernel-extra-build.log")
    run([sys.executable, ROOT / "tools/collect_kernel_import_crc.py", kernel, build,
         port / "mem_buf.o", stock, out / "kernel-crcs.json", "--build",
         "--build-log", out / "kernel-build.log"], out / "kernel-crc-review.log")
    run([sys.executable, ROOT / "tools/build_source_kernel_symvers.py", "--kernel", kernel,
         "--build", build, "--report", out / "kernel-crcs.json", "--extra", REF / "kernel-extra.json",
         "--stock", stock, "--output", out / "kernel.symvers"], out / "kernel-symvers.log")
    cmd = [sys.executable, ROOT / "tools/assemble_source_module_symvers.py", "--stock", stock,
           "--candidate", port / "mem_buf.o", "--kernel-symvers", out / "kernel.symvers",
           "--output", out / "providers.symvers", "--evidence", out / "providers.json"]
    for name, path in paths.items():
        cmd += ["--provider", name + "=" + str(path)]
    run(cmd, out / "provider-review.log")
    run(make + ["M=" + str(port), "KBUILD_EXTRA_SYMBOLS=" + str(out / "providers.symvers"),
                "KCFLAGS=-fdebug-prefix-map=" + str(port) + "=../nx809j-mem-buf", "modules"],
        out / "module-link.log")
    ko = port / "mem_buf.ko"
    for tool in ("compare_all_function_symbols", "compare_arm64_function_branches",
                 "compare_module_runtime", "compare_module_metadata", "compare_module_versions"):
        run([sys.executable, ROOT / ("tools/" + tool + ".py"), "--stock", stock, "--candidate", ko],
            out / (tool + ".json"))
    run([sys.executable, ROOT / "tools/compare_module_kcfi.py", "--stock", stock,
         "--candidate", ko, "--typeids"], out / "compare_module_kcfi.json")
    run([sys.executable, ROOT / "tools/compare_export_classes.py", "--stock", stock, "--candidate", ko],
        out / "export-classes.json")
    runtime = json.loads((out / "compare_module_runtime.json").read_text())
    functions = json.loads((out / "compare_arm64_function_branches.json").read_text())
    versions = json.loads((out / "compare_module_versions.json").read_text())
    metadata = json.loads((out / "compare_module_metadata.json").read_text())
    classes = json.loads((out / "export-classes.json").read_text())
    if not (runtime["match"] and functions["raw_matches"] == functions["stock_functions"] == 39
            and versions["imports"]["candidate_count"] == 123
            and not versions["imports"]["crc_differences"] and not versions["imports"]["stock_only"]
            and not versions["imports"]["candidate_only"] and classes["match"]
            and versions["exports"]["stock_count"] == versions["exports"]["candidate_count"] == 6
            and not versions["exports"]["stock_only"] and not versions["exports"]["candidate_only"]
            and all(x["match"] for x in metadata["metadata"].values())):
        raise SystemExit("Offline comparison did not match")
    kcfi = json.loads((out / "compare_module_kcfi.json").read_text())
    if (kcfi["stock_only"] or kcfi["candidate_only"] or kcfi["shared_tag_count"] != 27
            or not kcfi["typeids"]["match"] or len(kcfi["typeids"]["stock"]) != 22):
        raise SystemExit("Incomplete KCFI comparison")
    owners = json.loads((out / "providers.json").read_text())["providers"]
    counts = {"source_built_kernel": len(owners["vmlinux"]["imports"]),
              "source_built_module_export": sum(len(owners[n]["imports"]) for n in paths)}
    result = dict(stock_sha256=sha(stock), candidate_sha256=sha(ko), matching_import_crcs=123,
                  raw_function_matches=39, function_count=39, matching_export_count=len(versions["exports"]["matching"]),
                  matching_kcfi_prefixes=kcfi["shared_tag_count"],
                  matching_kcfi_typeids=len(kcfi["typeids"]["stock"]),
                  exports_match=classes["match"], normalized_runtime_match=True, device_test=False, signed=False,
                  provider_counts=counts,
                  module_provider_states={n: "offline_source_match" for n in paths},
                  provider_receipts=provider_receipts,
                  import_versions_match=True, export_versions_match=len(versions["exports"]["matching"]) == 6,
                  export_crc_differences=versions["exports"]["crc_differences"],
                  state="offline_source_match" if len(versions["exports"]["matching"]) == 6 else "partial_offline",
                  scope="Offline ELF sections and direct source-generated CRCs only.")
    (out / "report.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
