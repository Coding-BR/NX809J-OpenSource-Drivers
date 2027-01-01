#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build the FastRPC Gunyah transitive CRC providers without loading modules."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "references/nx809j-fastrpc-source-review"
MODULES = (
    ("gh_arm_drv", "gh-arm-drv", ("gh_get_irq", "gh_put_irq")),
    ("gh_dbl", "gh-dbl", ("gh_dbl_populate_cap_info", "gh_dbl_reset_cap_info")),
    ("gh_msgq", "gh-msgq", ("gh_msgq_populate_cap_info", "gh_msgq_reset_cap_info")),
    ("qcom-scm", "qcom-scm", ("qcom_scm_cfg_pddr_protected_region",)),
    ("mem-prot", "mem-prot", ("mem_prot_pool_alloc", "mem_prot_pool_free")),
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    return {line.split("\t")[1]: line.split("\t") for line in path.read_text().splitlines()}


def versions(path, option):
    text = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc.lower() for crc, name in (line.split() for line in text.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "stock-dir", "stock-symvers", "kernel-crcs", "mem-prot-kernel-crcs", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--device-config", action="store_true")
    a = p.parse_args()
    kernel, build, stock, baseline, kernel_crcs, mem_crcs, out = (
        getattr(a, n).resolve() for n in ("kernel", "kernel_out", "stock_dir", "stock_symvers",
                                          "kernel_crcs", "mem_prot_kernel_crcs", "output"))
    port = json.loads((ROOT / "variants/nx809j-fastrpc-port/sources.json").read_text())
    plan = json.loads((PLAN / "gh-rm-kernel-crc-plan.json").read_text())
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output directory without spaces or parentheses")
    if sha(baseline) != port["stock_symvers_sha256"] or sha(build / ".config") != ("693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b" if a.device_config else plan["kernel_config_sha256"]):
        raise SystemExit("Unexpected baseline or kernel configuration")
    if sha(stock / "gh_rm_drv.ko") != plan["stock_sha256"]:
        raise SystemExit("Unexpected gh_rm_drv")
    original = rows(baseline)
    produced = rows(kernel_crcs)
    mem_plan = json.loads((PLAN / "mem-prot-kernel-crc-plan.json").read_text())
    mem_rows = rows(mem_crcs)
    mem_planned = {n: crc for obj in mem_plan["objects"] for n, crc in obj["symbols"].items()}
    if set(mem_rows) != set(mem_planned) or any(mem_rows[n][0] != c for n, c in mem_planned.items()):
        raise SystemExit("Unexpected memory protection kernel CRCs")
    if sha(stock / "mem-prot.ko") != mem_plan["stock_sha256"]:
        raise SystemExit("Unexpected mem-prot")
    produced.update(mem_rows)
    expected = versions(stock / "gh_rm_drv.ko", "--show-modversions")
    heap_expected = versions(stock / "gh_rm_heap_manager.ko", "--show-modversions")
    all_expected = dict(expected, **heap_expected)
    all_expected.update(versions(stock / "mem-prot.ko", "--show-modversions"))
    planned = {n: crc for obj in plan["objects"] for n, crc in obj["symbols"].items()}
    planned.update(mem_planned)
    if set(produced) != set(planned):
        raise SystemExit("Unexpected kernel CRC set")
    for name, row in produced.items():
        if row[0] != planned[name] or row[0] != all_expected.get(name):
            raise SystemExit("Kernel CRC differs: " + name)
    out.mkdir(parents=True)
    reports = {}
    for module, slug, needed in MODULES:
        spec = json.loads((ROOT / ("references/nx809j-" + slug + "-source-abi/sources.json")).read_text())
        stock_report = json.loads((ROOT / ("validation/" + slug + "-source-abi-candidate.json")).read_text())
        stock_ko = stock / (module + ".ko")
        if sha(stock_ko) != stock_report["stock_sha256"]:
            raise SystemExit("Unexpected stock module: " + module)
        dest = out / module
        dest.mkdir()
        for entry in spec:
            src = ROOT / entry["path"]
            if sha(src) != entry["sha256"]:
                raise SystemExit("Source changed: " + str(src))
            target = dest / entry["target"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(src.read_bytes())
        extra = out / (module + "-inputs.symvers")
        merged = dict(original)
        for name, row in produced.items():
            if name in merged and merged[name][0] != row[0]:
                raise SystemExit("Conflicting CRC: " + name)
            merged[name] = row
        # Remove exports of this module to avoid duplicate export diagnostics.
        own = versions(stock_ko, "--show-exports")
        extra.write_text("".join("\t".join(merged[n]) + "\n" for n in sorted(merged) if n not in own))
        command = ["make", "-j8", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
                   "KBUILD_GENDWARFKSYMS_STABLE=1", "M=" + str(dest),
                   "KBUILD_EXTRA_SYMBOLS=" + str(extra), "KBUILD_MODPOST_WARN=1", "modules"]
        with (out / (module + ".log")).open("w") as log:
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
        ko = dest / (module + ".ko")
        exports, imports = versions(ko, "--show-exports"), versions(ko, "--show-modversions")
        stock_imports = versions(stock_ko, "--show-modversions")
        mismatched = {n: [stock_imports.get(n), imports.get(n)] for n in sorted(set(stock_imports) | set(imports))
                      if stock_imports.get(n) != imports.get(n)}
        if mismatched and module != "qcom-scm":
            raise SystemExit("Import CRCs differ: " + module + " " + str(mismatched))
        generated = rows(dest / "Module.symvers")
        for name in needed:
            row = generated[name][:]
            if row[0] != exports.get(name) or row[0] != all_expected.get(name):
                raise SystemExit("Export CRC differs: " + name)
            row[2] = module
            produced[name] = row
        reports[module] = {"sha256": sha(ko), "source_exports": list(needed),
                           "import_crc_differences": mismatched,
                           "source_imports": sorted(set(imports) & set(produced)),
                           "other_imports_use_diagnostic_table": len(set(imports) - set(produced))}
        print("Verified", module, flush=True)
    table = out / "chain.symvers"
    table.write_text("".join("\t".join(produced[n]) + "\n" for n in sorted(produced)))
    report = {"kernel_exports": sorted(planned), "modules": reports,
              "source_symvers_sha256": sha(table), "source_exports": sorted(produced),
              "device_test": False, "scope": "Selected transitive CRCs only. Other imports use the stock diagnostic table."}
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
