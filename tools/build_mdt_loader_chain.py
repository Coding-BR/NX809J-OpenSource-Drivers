#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build an experimental mdt_loader with source-generated import CRCs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-msm-eva-source-abi"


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
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "stock-dir", "kernel-crcs", "scm", "scm-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    a = parser.parse_args()
    kernel, build, stock, out = (p.resolve() for p in (a.kernel, a.kernel_out, a.stock_dir, a.output))
    plan = json.loads((REF / "mdt-loader-kernel-crc-plan.json").read_text())
    provider = json.loads((REF / "provider-plan.json").read_text())["providers"]["mdt_loader"]
    scm_report = json.loads(a.scm_report.read_text())
    original = stock / "mdt_loader.ko"
    scm = a.scm.resolve()
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output directory without spaces or parentheses")
    if sha(original) != plan["stock_sha256"] or sha(build / ".config") != plan["kernel_config_sha256"]:
        raise SystemExit("Stock module or configuration changed")
    if sha(scm) != scm_report["candidate_sha256"] or sha(stock / "qcom-scm.ko") != scm_report["stock_sha256"]:
        raise SystemExit("SCM does not match the verified source build")
    expected = versions(original, "--show-modversions")
    planned = {n: c for obj in plan["objects"] for n, c in obj["symbols"].items()}
    kernel_rows = rows(a.kernel_crcs)
    if set(kernel_rows) != set(planned) or any(kernel_rows[n][0] != c or expected.get(n) != c for n, c in planned.items()):
        raise SystemExit("Kernel CRC table differs from the plan")
    scm_exports = versions(scm, "--show-exports")
    stock_scm_exports = versions(stock / "qcom-scm.ko", "--show-exports")
    if scm_exports != stock_scm_exports:
        raise SystemExit("SCM export versions differ")
    # Obtain rows from the compiled provider, never from the stock diagnostic table.
    scm_rows = rows(scm.parent / "Module.symvers")
    merged = dict(kernel_rows)
    for n in sorted(set(expected) - set(merged)):
        if n not in scm_rows or scm_rows[n][0] != scm_exports.get(n) or scm_exports.get(n) != expected[n]:
            raise SystemExit("Missing source-built CRC: " + n)
        merged[n] = scm_rows[n][:]
        merged[n][2] = "qcom-scm"
    out.mkdir()
    for entry in provider["files"]:
        source = kernel / entry["kernel_path"] if "kernel_path" in entry else ROOT / entry["path"]
        if sha(source) != entry["sha256"]:
            raise SystemExit("Source changed: " + str(source))
        target = out / "module" / entry["target"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
    kbuild = REF / "kbuild/mdt_loader"
    if sha(kbuild) != provider["kbuild_sha256"]:
        raise SystemExit("Kbuild changed")
    (out / "module/Kbuild").write_bytes(kbuild.read_bytes())
    patch = plan["diagnostic_patch"]
    header = kernel / patch["header_source"]
    patch_file = ROOT / patch["path"]
    if sha(header) != patch["header_sha256"] or sha(patch_file) != patch["sha256"]:
        raise SystemExit("Diagnostic patch inputs changed")
    (out / "module/mdt_loader.h").write_bytes(header.read_bytes())
    subprocess.run(["patch", "--batch", "--forward", "-p1", "-i", str(patch_file)],
                   cwd=out / "module", check=True, stdout=subprocess.DEVNULL)
    symvers = out / "source-inputs.symvers"
    symvers.write_text("".join("\t".join(merged[n]) + "\n" for n in sorted(merged)))
    command = ["make", "-j8", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
               "KBUILD_GENDWARFKSYMS_STABLE=1", "M=" + str(out / "module"),
               "KBUILD_EXTRA_SYMBOLS=" + str(symvers), "modules"]
    with (out / "build.log").open("w") as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    ko = out / "module/mdt_loader.ko"
    actual = versions(ko, "--show-modversions")
    exports, stock_exports = versions(ko, "--show-exports"), versions(original, "--show-exports")
    if actual != expected:
        raise SystemExit("Built module import versions differ")
    export_differences = {n: [stock_exports.get(n), exports.get(n)]
                          for n in sorted(set(stock_exports) | set(exports))
                          if stock_exports.get(n) != exports.get(n)}
    if set(export_differences) != {"qcom_mdt_pas_init"}:
        raise SystemExit("Unexpected export version differences: " + str(export_differences))
    comparisons = {}
    for label, tool, options in (("functions", "compare_ledtrig_functions.py", []),
                                 ("runtime", "compare_module_runtime.py", ["--codetag-lines"])):
        raw = subprocess.check_output([sys.executable, str(ROOT / "tools" / tool),
                                       "--stock", str(original), "--candidate", str(ko), *options], text=True)
        (out / (label + ".json")).write_text(raw)
        comparisons[label] = json.loads(raw)
    functions = comparisons["functions"]
    matches = sum(bool(v["stock"]) and bool(v["candidate"]) and
                  v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"] for v in functions.values())
    report = {"stock_sha256": sha(original), "candidate_sha256": sha(ko),
              "matching_import_versions": len(actual), "kernel_source_imports": len(kernel_rows),
              "scm_source_imports": sorted(set(merged) - set(kernel_rows)),
              "matching_export_versions": len(exports) - len(export_differences),
              "export_differences": export_differences, "function_count": len(functions),
              "matching_raw_functions": matches,
              "normalized_runtime_match": comparisons["runtime"]["object_normalized_match"],
              "state": "partial_diagnostic", "device_test": False, "signed": False,
              "scope": "All import CRCs use source builds. The inferred patch remains incomplete. Export and runtime differences remain. No device test."}
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("Verified source import CRCs:", len(actual), "raw functions:", matches, "/", len(functions))


if __name__ == "__main__":
    main()
