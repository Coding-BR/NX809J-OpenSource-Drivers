#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Rebuild the FastRPC dependency SCM with source CRCs for missing imports.

The Gunyah provider is produced by build_fastrpc_source_providers.py.
Other transitive imports still use the stock diagnostic symbol table.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "references/nx809j-fastrpc-source-review"
SCM_INPUTS = {
    "qcom_tzmem": {"devm_qcom_tzmem_pool_new", "qcom_tzmem_alloc", "qcom_tzmem_enable",
                   "qcom_tzmem_free", "qcom_tzmem_to_phys"},
    "gh_rm_drv": {"gh_rm_get_this_vmid", "gh_rm_needs_scm_assign"},
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    result = {}
    for line in path.read_text().splitlines():
        row = line.split("\t")
        if len(row) != 5 or row[1] in result:
            raise ValueError("Invalid symbol table: " + str(path))
        result[row[1]] = row
    return result


def versions(path, option):
    output = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {n: c.lower() for c, n in (line.split() for line in output.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "stock-dir", "stock-symvers", "scm-kernel-crcs",
                 "mem-prot-kernel-crcs", "gh-rm-provider", "gh-rm-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    kernel, build, stock, baseline, scm_crcs, mem_crcs, gh, report_path, out = (
        getattr(a, n).resolve() for n in ("kernel", "kernel_out", "stock_dir", "stock_symvers",
                                          "scm_kernel_crcs", "mem_prot_kernel_crcs",
                                          "gh_rm_provider", "gh_rm_report", "output"))
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output directory without spaces or parentheses")
    port = json.loads((ROOT / "variants/nx809j-fastrpc-port/sources.json").read_text())
    plan = json.loads((PLAN / "scm-kernel-crc-plan.json").read_text())
    mem_plan = json.loads((PLAN / "mem-prot-kernel-crc-plan.json").read_text())
    if (sha(baseline) != port["stock_symvers_sha256"] or
            sha(build / ".config") != plan["kernel_config_sha256"] or
            sha(stock / "qcom-scm.ko") != plan["stock_sha256"]):
        raise SystemExit("Unexpected SCM inputs")
    gh_report = json.loads(report_path.read_text())["providers"]["gh_rm_drv"]
    if sha(gh / "gh_rm_drv.ko") != gh_report["sha256"] or gh_report["unresolved_transitive_imports"]:
        raise SystemExit("Gunyah provider does not match its build report")
    tz_stock = json.loads((ROOT / "validation/qcom-tzmem-source-abi-candidate.json").read_text())
    if sha(stock / "qcom_tzmem.ko") != tz_stock["stock_sha256"]:
        raise SystemExit("Unexpected TZMEM stock module")
    expected = versions(stock / "qcom-scm.ko", "--show-modversions")
    extra = rows(baseline)
    generated = {}
    for file, spec, selected in (
        (scm_crcs, plan, None), (mem_crcs, mem_plan, {"gen_pool_best_fit", "gen_pool_set_algo"})
    ):
        wanted = {n: c for obj in spec["objects"] for n, c in obj["symbols"].items()}
        table = rows(file)
        if set(table) != set(wanted) or any(table[n][0] != c for n, c in wanted.items()):
            raise SystemExit("Kernel source CRC table differs from plan")
        for name, row in table.items():
            if selected is None or name in selected:
                if expected.get(name) != row[0]:
                    raise SystemExit("SCM kernel import differs: " + name)
                generated[name] = row
    extra.update(generated)
    out.mkdir()

    def build_module(slug, name, inputs):
        dest = out / name
        dest.mkdir()
        manifest = json.loads((ROOT / ("references/nx809j-" + slug + "-source-abi/sources.json")).read_text())
        for entry in manifest:
            source = ROOT / entry["path"]
            if sha(source) != entry["sha256"]:
                raise SystemExit("Source changed: " + str(source))
            target = dest / entry["target"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
        own = versions(stock / (name + ".ko"), "--show-exports")
        table = {n: r for n, r in inputs.items() if n not in own}
        symvers = out / (name + ".symvers")
        symvers.write_text("".join("\t".join(table[n]) + "\n" for n in sorted(table)))
        command = ["make", "-j8", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
                   "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1", "CONFIG_DEBUG_INFO_BTF=",
                   "CONFIG_DEBUG_INFO_BTF_MODULES=", "M=" + str(dest),
                   "KCFLAGS=-fmacro-prefix-map=" + str(dest) + "=../soc-repo "
                   "-fdebug-prefix-map=" + str(dest) + "=../soc-repo/drivers/zte "
                   "-fdebug-prefix-map=" + str(build) + "=../nx809j-kernel-out",
                   "KBUILD_EXTRA_SYMBOLS=" + str(symvers), "KBUILD_MODPOST_WARN=1", "modules"]
        with (out / (name + ".log")).open("w") as log:
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
        return dest

    tz = build_module("qcom-tzmem", "qcom_tzmem", extra)
    for owner, folder in (("qcom_tzmem", tz), ("gh_rm_drv", gh)):
        table = rows(folder / "Module.symvers")
        actual = versions(folder / (owner + ".ko"), "--show-exports")
        original = versions(stock / (owner + ".ko"), "--show-exports")
        for name in SCM_INPUTS[owner]:
            if name not in table or table[name][0] != actual.get(name) or actual.get(name) != original.get(name) or actual.get(name) != expected.get(name):
                raise SystemExit("Provider export differs: " + name)
            row = table[name][:]
            row[2] = owner
            generated[name] = row
            extra[name] = row
    scm = build_module("qcom-scm", "qcom-scm", extra)
    ko = scm / "qcom-scm.ko"
    actual = versions(ko, "--show-modversions")
    exports = versions(ko, "--show-exports")
    stock_exports = versions(stock / "qcom-scm.ko", "--show-exports")
    if actual != expected or exports != stock_exports:
        raise SystemExit("SCM import or export versions differ")
    if "WARNING: modpost:" in (out / "qcom-scm.log").read_text():
        raise SystemExit("SCM has unresolved modpost symbols")
    comparisons = {}
    for label, tool, options in (
        ("functions", "compare_ledtrig_functions.py", []),
        ("runtime", "compare_module_runtime.py", ["--codetag-lines"]),
    ):
        output = subprocess.check_output([sys.executable, str(ROOT / "tools" / tool),
                                          "--stock", str(stock / "qcom-scm.ko"),
                                          "--candidate", str(ko), *options], text=True)
        (out / (label + ".json")).write_text(output)
        comparisons[label] = json.loads(output)
    functions = comparisons["functions"]
    raw_matches = sum(bool(v["stock"]) and bool(v["candidate"]) and
                      v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"]
                      for v in functions.values())
    runtime = comparisons["runtime"]["object_normalized_match"]
    if raw_matches != len(functions) or not runtime:
        raise SystemExit("SCM functions or normalized runtime differ")
    report = {"stock_sha256": sha(stock / "qcom-scm.ko"), "candidate_sha256": sha(ko),
              "matching_import_versions": len(actual), "matching_export_versions": len(exports),
              "function_count": len(functions), "matching_raw_functions": raw_matches,
              "normalized_runtime_match": runtime,
              "source_imports": sorted(set(actual) & set(generated)),
              "diagnostic_import_count": len(set(actual) - set(generated)),
              "device_test": False, "signed": False,
              "scope": "SCM ABI versions only. Other provider imports use diagnostic CRCs; firmware behavior is untested."}
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("Verified SCM import versions:", len(actual))


if __name__ == "__main__":
    main()
