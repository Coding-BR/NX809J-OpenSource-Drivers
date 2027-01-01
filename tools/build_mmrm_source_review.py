#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Review MMRM with source-generated kernel and clock export CRCs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from compare_module_kcfi import inspect

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-msm-eva-source-abi"
CLOCK_SYMBOLS = {"qcom_clk_crm_set_rate", "qcom_clk_get_voltage"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    output = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {n: c.lower() for c, n in (line.split() for line in output.splitlines())}


def rows(path):
    result = {}
    for line in path.read_text().splitlines():
        row = line.split("\t")
        if len(row) != 5 or row[1] in result:
            raise ValueError("Invalid symbol table: " + str(path))
        result[row[1]] = row
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("kernel", "kernel-out", "stock-dir", "kernel-crcs", "output"):
        p.add_argument("--" + n, type=Path, required=True)
    p.add_argument("--plan", type=Path, help="Override the pinned kernel CRC plan")
    a = p.parse_args()
    kernel, build, stock, out = (x.resolve() for x in (a.kernel, a.kernel_out, a.stock_dir, a.output))
    plan = json.loads((a.plan or REF / "mmrm-kernel-crc-plan.json").read_text())
    spec = json.loads((REF / "provider-plan.json").read_text())["providers"]["msm-mmrm"]
    clock = json.loads((ROOT / "references/nx809j-partial-candidates/clk-qcom.json").read_text())
    original = stock / "msm-mmrm.ko"
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output directory without spaces or parentheses")
    if sha(original) != plan["stock_sha256"] or sha(build / ".config") != plan["kernel_config_sha256"]:
        raise SystemExit("Stock module or configuration changed")
    if sha(stock / "clk-qcom.ko") != clock["stock_sha256"]:
        raise SystemExit("Stock clock module changed")
    expected = versions(original, "--show-modversions")
    planned = {n: c for obj in plan["objects"] for n, c in obj["symbols"].items()}
    table = rows(a.kernel_crcs)
    if (set(table) != set(planned) or set(expected) != set(planned) | CLOCK_SYMBOLS
            or any(table[n][0] != c or expected.get(n) != c for n, c in planned.items())):
        raise SystemExit("Kernel CRCs differ from plan")
    out.mkdir()
    clock_dir = out / "clock"
    clock_dir.mkdir()
    for e in clock["donor_sources"] + clock["sources"]:
        src = ROOT / e["local_path"]
        if sha(src) != e["sha256"]:
            raise SystemExit("Clock source changed: " + str(src))
        if "kernel_path" in e:
            dest = clock_dir / e["kernel_path"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(src.read_bytes())
    for e in clock["source_replacements"]:
        dest = clock_dir / e["kernel_path"]
        data = dest.read_bytes()
        before, after = e["before"].encode(), e["after"].encode()
        if data.count(before) != 1:
            raise SystemExit("Clock replacement did not match")
        dest.write_bytes(data.replace(before, after))
    (clock_dir / "Makefile").write_bytes((ROOT / clock["makefile"]).read_bytes())
    cmd = ["make", "-j8", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
           "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
           "M=" + str(clock_dir), "drivers/clk/qcom/common.o"]
    with (out / "clock-build.log").open("w") as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
    obj = clock_dir / "drivers/clk/qcom/common.o"
    with tempfile.TemporaryDirectory(prefix="nx809j-clock-modpost-") as tmp:
        tmp = Path(tmp)
        (tmp / "vmlinux.o").symlink_to(obj)
        (tmp / ".vmlinux.objs").write_text(str(obj) + "\n")
        subprocess.run([str(build / "scripts/mod/modpost"), "-M", "-m", "-o",
                        "Module.symvers", "vmlinux.o"], cwd=tmp, check=True,
                       stdout=subprocess.DEVNULL)
        clock_rows = rows(tmp / "Module.symvers")
    stock_exports = versions(stock / "clk-qcom.ko", "--show-exports")
    for n in CLOCK_SYMBOLS:
        if n not in clock_rows or clock_rows[n][0] != expected[n] or stock_exports.get(n) != expected[n]:
            raise SystemExit("Clock export differs: " + n)
        table[n] = clock_rows[n][:]
        table[n][2] = "clk-qcom"
    extra = out / "source-inputs.symvers"
    extra.write_text("".join("\t".join(table[n]) + "\n" for n in sorted(table)))
    dest = out / "module"
    dest.mkdir()
    for e in spec["files"]:
        src = ROOT / e["path"]
        if sha(src) != e["sha256"]:
            raise SystemExit("MMRM source changed: " + str(src))
        target = dest / e["target"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(src.read_bytes())
    kbuild = REF / "kbuild/msm-mmrm"
    if sha(kbuild) != spec["kbuild_sha256"]:
        raise SystemExit("MMRM Kbuild changed")
    (dest / "Kbuild").write_bytes(kbuild.read_bytes())
    cmd = ["make", "-j8", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
           "KBUILD_GENDWARFKSYMS_STABLE=1", "M=" + str(dest),
           "KCFLAGS=-ffile-prefix-map=" + str(dest) + "=../vendor/qcom/opensource/mmrm-driver/driver",
           "KBUILD_EXTRA_SYMBOLS=" + str(extra), "modules"]
    with (out / "build.log").open("w") as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
    ko = dest / "msm-mmrm.ko"
    if versions(ko, "--show-modversions") != expected:
        raise SystemExit("MMRM import versions differ")
    exports, stock_exports = versions(ko, "--show-exports"), versions(original, "--show-exports")
    differences = {n: [stock_exports.get(n), exports.get(n)]
                   for n in sorted(set(stock_exports) | set(exports)) if stock_exports.get(n) != exports.get(n)}
    comparisons = {}
    for label, tool, opts in (("functions", "compare_ledtrig_functions.py", []),
                              ("runtime", "compare_module_runtime.py", ["--codetag-lines"])):
        raw = subprocess.check_output([sys.executable, str(ROOT / "tools" / tool),
                                       "--stock", str(original), "--candidate", str(ko), *opts], text=True)
        (out / (label + ".json")).write_text(raw)
        comparisons[label] = json.loads(raw)
    functions = comparisons["functions"]
    matches = sum(bool(v["stock"] and v["candidate"]) and
                  v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"] for v in functions.values())
    old, new = inspect(original), inspect(ko)
    shared = old.keys() & new.keys()
    report = {"stock_sha256": sha(original), "candidate_sha256": sha(ko), "kernel_source_imports": len(planned),
              "clock_source_imports": sorted(CLOCK_SYMBOLS), "matching_import_versions": len(expected),
              "export_count": len(exports), "matching_exports": len(exports) - len(differences),
              "export_differences": differences, "function_count": len(functions), "matching_raw_functions": matches,
              "shared_kcfi_tags": len(shared), "kcfi_differences": sorted(n for n in shared if old[n] != new[n]),
              "stock_only_kcfi": sorted(old.keys() - new.keys()), "candidate_only_kcfi": sorted(new.keys() - old.keys()),
              "normalized_runtime_match": comparisons["runtime"]["object_normalized_match"],
              "device_test": False, "signed": False, "scope": "Source CRCs only. Clock object ABI is checked, not the full clock provider."}
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("Verified source imports:", len(expected), "raw functions:", matches, "/", len(functions))


if __name__ == "__main__":
    main()
