#!/usr/bin/env python3
"""Compare compiled SM8850 vendor exports with all verified NX809J module imports."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import subprocess
from audit_stock_provider_abis import ROOT, read_versions

PROVIDERS = (
    "drivers/virt/gunyah/gh_msgq",
    "drivers/soc/qcom/mem_buf/mem_buf_dma_buf",
    "drivers/dma-buf/heaps/qcom_sg_ops",
    "kernel/trace/ipc_logging",
    "kernel/trace/ipc_logging_debug",
)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-out", type=Path, required=True)
    p.add_argument("--kernel-out", type=Path, required=True)
    p.add_argument("--stock-modules", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    usage = defaultdict(Counter)
    with (ROOT / "inventory/vendor_dlkm.csv").open(newline="") as stream:
        inventory = list(csv.DictReader(stream))
    for row in inventory:
        path = a.stock_modules / row["file"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise SystemExit("Stock module SHA-256 mismatch: " + row["file"])
        for symbol, crc in read_versions(path, "--show-modversions").items():
            usage[symbol][crc] += 1
    generator = a.kernel_out / "scripts/gendwarfksyms/gendwarfksyms"
    symbols, differences, objects = {}, {}, []
    for source in PROVIDERS:
        obj = a.source_out / (source + ".o")
        nm = subprocess.check_output(["nm", "--defined-only", str(obj)], text=True)
        exported = {line.split()[-1].removeprefix("__export_symbol_")
                    for line in nm.splitlines() if line.split() and
                    line.split()[-1].startswith("__export_symbol_")}
        requested = sorted(exported & usage.keys())
        if not requested:
            objects.append({"source": source + ".c", "used_exports": 0})
            continue
        proc = subprocess.run([str(generator), "-s", str(obj)],
                              input="\n".join(requested) + "\n",
                              capture_output=True, text=True, check=True)
        generated = {}
        for line in proc.stdout.splitlines():
            tag, symbol, crc = line.split()
            if tag != "#SYMVER" or symbol not in requested:
                raise SystemExit("Unexpected generated version: " + line)
            generated[symbol] = f"0x{int(crc, 16):08x}"
        if set(generated) != set(requested):
            raise SystemExit("Missing generated versions: " + source)
        for symbol, crc in generated.items():
            if symbol in symbols or symbol in differences:
                raise SystemExit("Duplicate provider: " + symbol)
            record = {"compiled_crc": crc, "source": source + ".c",
                      "kind": "source_built_vendor",
                      "stock_import_crcs_and_counts": dict(sorted(usage[symbol].items()))}
            if set(usage[symbol]) == {crc}:
                symbols[symbol] = record
            else:
                differences[symbol] = record
        objects.append({"source": source + ".c", "used_exports": len(requested)})
    report = {"scope": "Source-built SM8850 vendor objects compared with verified NX809J imports",
              "module_count": len(inventory), "objects": objects,
              "matching_imports": sum(sum(r["stock_import_crcs_and_counts"].values())
                                      for r in symbols.values()),
              "symbols": symbols, "differences": differences}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Matched {len(symbols)} vendor exports, {report['matching_imports']} imports")


if __name__ == "__main__":
    main()
