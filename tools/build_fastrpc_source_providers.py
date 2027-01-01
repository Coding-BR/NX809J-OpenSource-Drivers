#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build the two FastRPC direct providers and assemble source-generated CRCs."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-msm-eva-source-abi"
STOCK_HASHES = {
    "mem_buf_dev": "de72367f6bdc39a63c456a2d37689c92e48a5b1c1cb5f4d8f667340d74bc09e8",
    "qcom_glink": "4a2386caba54cced95195075eb1eef645a0d108d51d6ad8a0ea47af85ddee2ab",
    "gh_rm_heap_manager": "c23e890439dbc8349565f95e5e88d88158d9fab11612a007469189d1bc7d9289",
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


def versions(path, mode):
    output = subprocess.check_output(["modprobe", mode, str(path)], text=True)
    return {n: c.lower() for c, n in (line.split() for line in output.splitlines())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("kernel", "kernel-out", "stock-dir", "stock-symvers", "kernel-crcs", "xarray-crcs", "chain-symvers", "chain-report", "output"):
        parser.add_argument("--" + option, type=Path, required=True)
    parser.add_argument("--device-config", action="store_true")
    args = parser.parse_args()
    kernel, build, stock_dir, baseline, kernel_crcs, out = (
        getattr(args, n).resolve() for n in
        ("kernel", "kernel_out", "stock_dir", "stock_symvers", "kernel_crcs", "output")
    )
    port = json.loads((ROOT / "variants/nx809j-fastrpc-port/sources.json").read_text())
    plans = json.loads((REF / "provider-plan.json").read_text())["providers"]
    target = stock_dir / "frpc-adsprpc.ko"
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output directory without spaces or parentheses")
    for path, expected in ((target, port["stock_sha256"]), (baseline, port["stock_symvers_sha256"]),
                           (build / ".config", "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b" if args.device_config else port["kernel_config_sha256"])):
        if sha(path) != expected:
            raise SystemExit("Input changed: " + str(path))
    expected = versions(target, "--show-modversions")
    combined = rows(kernel_crcs)
    for name, row in combined.items():
        if expected.get(name) != row[0]:
            raise SystemExit("Kernel CRC differs: " + name)
    out.mkdir(parents=True)
    mem_imports = versions(stock_dir / "mem_buf_dev.ko", "--show-modversions")
    xarray = rows(args.xarray_crcs.resolve())
    if set(xarray) != {"__xa_alloc", "__xa_insert", "xa_erase", "xa_store"}:
        raise SystemExit("Unexpected XArray source table")
    if any(mem_imports.get(n) != row[0] for n, row in xarray.items()):
        raise SystemExit("XArray CRC differs from memory provider")
    chain = rows(args.chain_symvers.resolve())
    chain_report = json.loads(args.chain_report.read_text())
    if sha(args.chain_symvers.resolve()) != chain_report["source_symvers_sha256"] or set(chain) != set(chain_report["source_exports"]):
        raise SystemExit("Unexpected Gunyah source table")
    if len(chain) != 20:
        raise SystemExit("Unexpected Gunyah source export count")
    source_extra = dict(xarray)
    for name, row in chain.items():
        if name in source_extra:
            raise SystemExit("Duplicate source CRC: " + name)
        source_extra[name] = row
    providers = {}
    for name in ("gh_rm_drv", "gh_rm_heap_manager", "mem_buf_dev", "qcom_glink"):
        stock = stock_dir / (name + ".ko")
        stock_hash = plans[name]["stock_sha256"] if name == "gh_rm_drv" else STOCK_HASHES[name]
        if sha(stock) != stock_hash:
            raise SystemExit("Stock provider changed: " + name)
        dest = out / name
        dest.mkdir()
        if name in ("gh_rm_drv", "mem_buf_dev"):
            plan = plans[name]
            for entry in plan["files"]:
                source = kernel / entry["kernel_path"] if "kernel_path" in entry else ROOT / entry["path"]
                if sha(source) != entry["sha256"]:
                    raise SystemExit("Source changed: " + str(source))
                path = dest / entry["target"]
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(source.read_bytes())
            kbuild = REF / "kbuild" / name
            if sha(kbuild) != plan["kbuild_sha256"]:
                raise SystemExit("Memory provider Kbuild changed")
            (dest / "Kbuild").write_bytes(kbuild.read_bytes())
            if name == "mem_buf_dev":
                trace = dest / "drivers/soc/qcom/mem_buf/trace-mem-buf.h"
                data = trace.read_text()
                old = "#define TRACE_INCLUDE_PATH ../../../drivers/soc/qcom/mem_buf/"
                if data.count(old) != 1:
                    raise SystemExit("Unexpected memory trace header")
                trace.write_text(data.replace(old, "#define TRACE_INCLUDE_PATH ."))
        elif name == "gh_rm_heap_manager":
            manifest = ROOT / "references/nx809j-gh-rm-heap-manager-source-abi/sources.json"
            for entry in json.loads(manifest.read_text()):
                source = ROOT / entry["path"]
                if sha(source) != entry["sha256"]:
                    raise SystemExit("Heap source changed: " + str(source))
                path = dest / entry["target"]
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(source.read_bytes())
        else:
            source_manifest = json.loads((ROOT / "references/nx809j-qcom-glink/sources.json").read_text())
            for entry in source_manifest:
                source = ROOT / entry["path"]
                if sha(source) != entry["local_sha256"]:
                    raise SystemExit("GLINK source changed: " + str(source))
            shutil.copytree(ROOT / "drivers/qcom_glink", dest, dirs_exist_ok=True)
            # External Kbuild flags used by the existing GLINK source-link review.
            with (dest / "Makefile").open("a") as f:
                f.write("ccflags-y += -I$(src)/include -I$(src) -I$(srctree) "
                        "-I$(srctree)/drivers/rpmsg -DCONFIG_IPC_LOGGING=1 "
                        "-DCONFIG_RPMSG_QCOM_GLINK=1\n")
        extra = out / (name + "-diagnostic.symvers")
        subprocess.run([sys.executable, str(ROOT / "tools/prepare_module_symvers.py"),
                        "--input", str(baseline), "--output", str(extra), "--exclude", str(stock)],
                       check=True)
        diagnostic = rows(extra)
        own = versions(stock, "--show-exports")
        for symbol, row in source_extra.items():
            if symbol in own:
                continue
            if symbol in diagnostic and diagnostic[symbol][0] != row[0]:
                raise SystemExit("Conflicting diagnostic CRC: " + symbol)
            diagnostic[symbol] = row
        extra.write_text("".join("\t".join(diagnostic[n]) + "\n" for n in sorted(diagnostic)))
        command = ["make", "-j8", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
                   "KBUILD_GENDWARFKSYMS_STABLE=1", "M=" + str(dest), "NX809J_ROOT=" + str(ROOT),
                   "KBUILD_EXTRA_SYMBOLS=" + str(extra), "KBUILD_MODPOST_WARN=1", "modules"]
        log = out / (name + ".log")
        with log.open("w") as f:
            subprocess.run(command, stdout=f, stderr=subprocess.STDOUT, check=True)
        ko = dest / (name + ".ko")
        exports = versions(ko, "--show-exports")
        module_rows = rows(dest / "Module.symvers")
        stock_exports = versions(stock, "--show-exports")
        log_text = log.read_text()
        warnings = sorted(set(re.findall(r'WARNING: modpost: "([^"]+)"[^\n]* undefined!', log_text)))
        if name in ("gh_rm_drv", "gh_rm_heap_manager"):
            needed = ({"gh_rm_mem_donate", "gh_rm_heap_query", "gh_rm_add_heap_memory",
                       "gh_rm_remove_heap_memory"} if name == "gh_rm_drv" else
                      {"gh_rm_heap_memlend_prealloc", "gh_rm_heap_shrink"})
            for symbol in needed:
                consumer = (versions(stock_dir / "gh_rm_heap_manager.ko", "--show-modversions")
                            if symbol in {"gh_rm_heap_query", "gh_rm_add_heap_memory", "gh_rm_remove_heap_memory"}
                            else mem_imports)
                if (exports.get(symbol) != consumer.get(symbol) or
                        exports.get(symbol) != stock_exports.get(symbol) or symbol not in module_rows):
                    raise SystemExit("Gunyah provider CRC differs: " + symbol)
                row = module_rows[symbol][:]
                row[2] = name
                source_extra[symbol] = row
            imports = versions(ko, "--show-modversions")
            original_imports = versions(stock, "--show-modversions")
            if imports != original_imports or warnings:
                raise SystemExit("Gunyah import versions or dependencies differ: " + name)
            providers[name] = {"sha256": sha(ko), "consumer_symbols": sorted(needed), "matching_import_versions": len(imports),
                               "source_imports": sorted(set(imports) & set(source_extra)),
                               "diagnostic_import_count": len(set(imports) - set(source_extra)),
                               "unresolved_transitive_imports": warnings}
            continue
        if name == "mem_buf_dev":
            if warnings or versions(ko, "--show-modversions") != mem_imports:
                raise SystemExit("Memory provider imports remain unresolved or differ")
        needed = sorted(set(expected) & set(exports))
        if not needed:
            raise SystemExit("No direct exports from " + name)
        for symbol in needed:
            if exports[symbol] != expected[symbol] or stock_exports.get(symbol) != exports[symbol]:
                raise SystemExit("Provider CRC differs: " + symbol)
            if symbol in combined or module_rows[symbol][0] != exports[symbol]:
                raise SystemExit("Conflicting provider: " + symbol)
            row = module_rows[symbol][:]
            row[2] = name
            combined[symbol] = row
        providers[name] = {"sha256": sha(ko), "direct_symbols": {n: exports[n] for n in needed},
                           "unresolved_transitive_imports": warnings}
    if set(combined) != set(expected):
        raise SystemExit("Missing direct symbols: " + ", ".join(sorted(set(expected) - set(combined))))
    table = out / "source-providers.symvers"
    table.write_text("".join("\t".join(combined[n]) + "\n" for n in sorted(combined)))
    owned = out / "source-providers-owned.symvers"
    ownership_report = out / "provider-ownership.json"
    subprocess.run([sys.executable, str(ROOT / "tools/prepare_fastrpc_provider_owners.py"),
                    "--source", str(table), "--stock-dir", str(stock_dir),
                    "--output", str(owned), "--report", str(ownership_report)], check=True)
    report = {"stock_sha256": sha(target), "kernel_crcs_sha256": sha(kernel_crcs),
              "source_symvers_sha256": sha(table), "kernel_source_crcs": len(rows(kernel_crcs)),
              "owned_source_symvers_sha256": sha(owned), "provider_ownership_report_sha256": sha(ownership_report),
              "module_source_crcs": sum(len(p.get("direct_symbols", {})) for p in providers.values()),
              "xarray_crcs_sha256": sha(args.xarray_crcs.resolve()),
              "providers": providers, "memory_import_count": len(mem_imports),
              "memory_source_imports": len(set(mem_imports) & set(source_extra)),
              "chain_source_symvers_sha256": sha(args.chain_symvers.resolve()),
              "scope": "Selected Gunyah and memory imports use source CRCs. Other provider imports use the stock diagnostic table.",
              "device_test": False}
    (out / "source-abi.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("Verified source-generated direct CRCs:", len(combined))


if __name__ == "__main__":
    main()
