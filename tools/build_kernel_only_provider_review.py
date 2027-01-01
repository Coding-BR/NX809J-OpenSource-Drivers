#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build a pinned provider using only source-generated kernel import CRCs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from compare_module_kcfi import inspect

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-msm-eva-source-abi"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    output = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {n: c.lower() for c, n in (line.split() for line in output.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--provider", choices=("llcc-qcom", "gh_msgq"), required=True)
    for name in ("kernel", "kernel-out", "stock", "kernel-crcs", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--plan", type=Path, help="Override the pinned kernel CRC plan")
    a = p.parse_args()
    kernel, build, out = (x.resolve() for x in (a.kernel, a.kernel_out, a.output))
    slug = "llcc" if a.provider == "llcc-qcom" else "gh-msgq"
    plan_path = a.plan or REF / (slug + "-kernel-crc-plan.json")
    plan = json.loads(plan_path.read_text())
    spec = json.loads((REF / "provider-plan.json").read_text())["providers"][a.provider]
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output directory without spaces or parentheses")
    if sha(a.stock) != plan["stock_sha256"] or sha(build / ".config") != plan["kernel_config_sha256"]:
        raise SystemExit("Stock module or kernel configuration changed")
    expected = versions(a.stock, "--show-modversions")
    planned = {n: c for obj in plan["objects"] for n, c in obj["symbols"].items()}
    table = {}
    for line in a.kernel_crcs.read_text().splitlines():
        row = line.split("\t")
        if len(row) != 5 or row[1] in table:
            raise SystemExit("Invalid source CRC table")
        table[row[1]] = row
    if set(table) != set(expected) or any(table[n][0] != c or expected.get(n) != c for n, c in planned.items()) or set(planned) != set(expected):
        raise SystemExit("Source CRCs differ from the pinned plan")
    out.mkdir()
    dest = out / "module"
    dest.mkdir()
    for entry in spec["files"]:
        src = kernel / entry["kernel_path"] if "kernel_path" in entry else ROOT / entry["path"]
        if sha(src) != entry["sha256"]:
            raise SystemExit("Source changed: " + str(src))
        target = dest / entry["target"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(src.read_bytes())
    kbuild = REF / "kbuild" / a.provider
    if sha(kbuild) != spec["kbuild_sha256"]:
        raise SystemExit("Kbuild changed")
    (dest / "Kbuild").write_bytes(kbuild.read_bytes())
    extra = out / "source-inputs.symvers"
    extra.write_bytes(a.kernel_crcs.read_bytes())
    cmd = ["make", "-j8", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
           "KBUILD_GENDWARFKSYMS_STABLE=1", "M=" + str(dest), "KBUILD_EXTRA_SYMBOLS=" + str(extra), "modules"]
    if a.provider == "llcc-qcom":
        cmd.insert(-1, "KCFLAGS=-ffile-prefix-map=" + str(dest) + "=../soc-repo")
    if a.provider == "gh_msgq":
        cmd.insert(-1, "KCFLAGS=-fmacro-prefix-map=" + str(dest) + "=../soc-repo")
    with (out / "build.log").open("w") as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
    ko = dest / (spec["owner"] + ".ko")
    imports = versions(ko, "--show-modversions")
    exports = versions(ko, "--show-exports")
    stock_exports = versions(a.stock, "--show-exports")
    if imports != expected:
        raise SystemExit("Built import versions differ")
    differences = {n: [stock_exports.get(n), exports.get(n)]
                   for n in sorted(set(stock_exports) | set(exports)) if stock_exports.get(n) != exports.get(n)}
    stock_kcfi, candidate_kcfi = inspect(a.stock), inspect(ko)
    shared = stock_kcfi.keys() & candidate_kcfi.keys()
    kcfi_differences = {n: [stock_kcfi[n], candidate_kcfi[n]] for n in sorted(shared)
                        if stock_kcfi[n] != candidate_kcfi[n]}
    comparisons = {}
    for label, tool, options in (
        ("functions", "compare_ledtrig_functions.py", []),
        ("runtime", "compare_module_runtime.py", ["--codetag-lines"]),
    ):
        raw = subprocess.check_output([sys.executable, str(ROOT / "tools" / tool),
                                       "--stock", str(a.stock), "--candidate", str(ko), *options], text=True)
        (out / (label + ".json")).write_text(raw)
        comparisons[label] = json.loads(raw)
    functions = comparisons["functions"]
    matches = sum(bool(v["stock"] and v["candidate"]) and
                  v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"] for v in functions.values())
    report = {"stock_sha256": sha(a.stock), "candidate_sha256": sha(ko),
              "source_kernel_imports": len(imports), "export_count": len(exports),
              "shared_kcfi_tags": len(shared), "kcfi_differences": kcfi_differences,
              "stock_only_kcfi": sorted(stock_kcfi.keys() - candidate_kcfi.keys()),
              "candidate_only_kcfi": sorted(candidate_kcfi.keys() - stock_kcfi.keys()),
              "matching_exports": len(exports) - len(differences), "export_differences": differences,
              "function_count": len(functions), "matching_raw_functions": matches,
              "normalized_runtime_match": comparisons["runtime"]["object_normalized_match"],
              "device_test": False, "signed": False,
              "scope": "Source-generated imports only. Runtime comparison and hardware validation remain separate."}
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("Verified source imports:", len(imports), "raw functions:", matches, "/", len(functions))


if __name__ == "__main__":
    main()
