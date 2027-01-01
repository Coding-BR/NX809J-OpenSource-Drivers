#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build pinned source providers and assemble the direct msm-eva ABI table."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-msm-eva-source-abi"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def module_symbols(path, mode):
    result = subprocess.check_output(["modprobe", mode, str(path)], text=True)
    return {name: crc.lower() for crc, name in (line.split() for line in result.splitlines())}


def read_rows(path):
    result = {}
    for line in path.read_text().splitlines():
        crc, name, owner, kind, namespace = line.split("\t")
        if name in result:
            raise ValueError("Duplicate symbol " + name)
        result[name] = [crc.lower(), name, owner, kind, namespace]
    return result


def replace_once(path, old, new):
    data = path.read_bytes()
    old, new = old.encode(), new.encode()
    if data.count(old) != 1:
        raise ValueError("Unexpected source for adaptation: " + str(path))
    path.write_bytes(data.replace(old, new))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("kernel", "kernel-out", "stock-dir", "stock-symvers", "stock",
                "kernel-crcs", "output"):
        p.add_argument("--" + arg, type=Path, required=True)
    p.add_argument("--device-config", action="store_true", help="Use the reviewed device configuration")
    a = p.parse_args()
    kernel, build, stock_dir, out = (x.resolve() for x in
                                    (a.kernel, a.kernel_out, a.stock_dir, a.output))
    plan = json.loads((REF / "provider-plan.json").read_text())
    port = json.loads((ROOT / "variants/nx809j-msm-eva-port/sources.json").read_text())
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output directory without spaces or parentheses")
    if sha(a.stock_symvers) != plan["stock_symvers_sha256"] or sha(a.stock) != port["stock_sha256"]:
        raise SystemExit("Stock inputs differ from the pinned inputs")
    expected_config = ("693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"
                       if a.device_config else port["kernel_config_sha256"])
    if sha(build / ".config") != expected_config:
        raise SystemExit("Kernel configuration differs")
    for f in plan["external_files"]:
        if sha(ROOT / f["path"]) != f["sha256"]:
            raise SystemExit("External header differs: " + f["path"])
    expected = module_symbols(a.stock, "--show-modversions")
    kernel_rows = read_rows(a.kernel_crcs)
    if any(n not in expected or expected[n] != row[0] for n, row in kernel_rows.items()):
        raise SystemExit("Kernel CRCs differ from target imports")
    out.mkdir(parents=True)
    baseline = read_rows(a.stock_symvers)
    source_rows = dict(kernel_rows)
    reports = {}
    for name, spec in sorted(plan["providers"].items()):
        stock = stock_dir / spec["stock_module"]
        if sha(stock) != spec["stock_sha256"]:
            raise SystemExit("Stock provider differs: " + name)
        original_exports = module_symbols(stock, "--show-exports")
        dest = out / name
        dest.mkdir()
        for f in spec["files"]:
            src = kernel / f["kernel_path"] if "kernel_path" in f else ROOT / f["path"]
            if sha(src) != f["sha256"]:
                raise SystemExit("Provider source differs: " + str(src))
            target = dest / f["target"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(src.read_bytes())
        kbuild = REF / "kbuild" / name
        if sha(kbuild) != spec["kbuild_sha256"]:
            raise SystemExit("Kbuild differs: " + name)
        (dest / "Kbuild").write_bytes(kbuild.read_bytes())
        if name == "mem_buf_dev":
            replace_once(dest / "drivers/soc/qcom/mem_buf/trace-mem-buf.h",
                         "#define TRACE_INCLUDE_PATH ../../../drivers/soc/qcom/mem_buf/",
                         "#define TRACE_INCLUDE_PATH .")
        if name == "fastrpc":
            replace_once(dest / "dsp/fastrpc.c", "#include <linux/msm_dma_iommu_mapping.h>\n", "")
            replace_once(dest / "dsp/fastrpc_trace.h",
                         "#define TRACE_INCLUDE_PATH DSP_TRACE_INCLUDE_PATH",
                         "#define TRACE_INCLUDE_PATH .")
        # This table supplies the provider's own transitive imports for diagnosis.
        # The final target uses only independently compiled exports.
        extra = out / (name + "-diagnostic.symvers")
        extra.write_text("".join("\t".join(row) + "\n" for n, row in baseline.items()
                                 if n not in original_exports))
        command = ["make", "-j8", "-C", str(kernel), "O=" + str(build),
                   "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1",
                   "M=" + str(dest), "NX809J_ROOT=" + str(ROOT),
                   "KBUILD_EXTRA_SYMBOLS=" + str(extra), "KBUILD_MODPOST_WARN=1", "modules"]
        log = out / (name + ".log")
        with log.open("w") as stream:
            subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, check=True)
        ko = dest / (spec["owner"] + ".ko")
        exports = module_symbols(ko, "--show-exports")
        rows = read_rows(dest / "Module.symvers")
        if {n: row[0] for n, row in rows.items()} != exports:
            raise SystemExit("Module.symvers differs from compiled exports: " + name)
        needed = sorted(set(expected) & set(exports))
        for symbol in needed:
            if exports[symbol] != expected[symbol] or symbol in source_rows:
                raise SystemExit("Conflicting source CRC: " + symbol)
            row = rows[symbol][:]
            row[2] = spec["owner"]
            source_rows[symbol] = row
        warnings = sorted(set(re.findall(r'WARNING: modpost: "([^"]+)"[^\n]* undefined!', log.read_text())))
        reports[name] = {"compiled_sha256": sha(ko), "exports": len(exports),
                         "matching_direct_symbols": {n: exports[n] for n in needed},
                         "unresolved_transitive_imports": warnings}
    missing = sorted(set(expected) - set(source_rows))
    report = {"direct_imports": len(expected), "kernel_source_crcs": len(kernel_rows),
              "module_source_crcs": len(source_rows) - len(kernel_rows),
              "missing_direct_symbols": missing, "providers": reports,
              "scope": "Provider transitive imports use stock diagnostic symvers. No device test."}
    (out / "source-abi.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    if missing:
        raise SystemExit("Missing source-built direct imports: " + ", ".join(missing))
    (out / "source-providers.symvers").write_text(
        "".join("\t".join(source_rows[n]) + "\n" for n in sorted(source_rows)))
    print("Verified source-built direct imports:", len(source_rows))


if __name__ == "__main__":
    main()
