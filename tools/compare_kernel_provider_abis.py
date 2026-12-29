#!/usr/bin/env python3
"""Compare source-built kernel object export CRCs with the verified stock imports."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import subprocess
from audit_stock_provider_abis import ROOT, read_versions

MANIFEST = ROOT / "references/nx809j-kernel-provider-batch/sources.json"
QMI_MANIFEST = ROOT / "references/nx809j-qmi-provider/sources.json"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kernel-source", type=Path, required=True)
    p.add_argument("--kernel-out", type=Path, required=True)
    p.add_argument("--stock-modules", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--qmi-object", type=Path, help="Alternate source-built QMI object")
    a = p.parse_args()
    sources = json.loads(MANIFEST.read_text())
    with (ROOT / "inventory/vendor_dlkm.csv").open(newline="") as stream:
        inventory = list(csv.DictReader(stream))
    imports = {}
    usage = defaultdict(Counter)
    for row in inventory:
        path = a.stock_modules / row["file"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError("Stock hash mismatch: " + row["file"])
        versions = read_versions(path, "--show-modversions")
        imports[row["file"]] = versions
        for symbol, crc in versions.items():
            usage[symbol][crc] += 1
    generator = a.kernel_out / "scripts/gendwarfksyms/gendwarfksyms"
    symbols, objects = {}, []
    for source in sources:
        for entry in [source, *source.get("included_sources", [])]:
            src = a.kernel_source / entry["kernel_path"]
            if hashlib.sha256(src.read_bytes()).hexdigest() != entry["sha256"]:
                raise ValueError("Kernel source hash mismatch: " + str(src))
        obj = a.kernel_out / Path(source["kernel_path"]).with_suffix(".o")
        nm = subprocess.check_output(["nm", "--defined-only", str(obj)], text=True)
        exports = {line.split()[-1].removeprefix("__export_symbol_")
                   for line in nm.splitlines() if line.split() and
                   line.split()[-1].startswith("__export_symbol_")}
        requested = sorted(exports & usage.keys())
        if not requested:
            objects.append({"source": source["kernel_path"], "compared_symbols": 0})
            continue
        proc = subprocess.run([str(generator), "-s", str(obj)], input="\n".join(requested) + "\n",
                              capture_output=True, text=True, check=True)
        generated = {}
        for line in proc.stdout.splitlines():
            tag, symbol, crc = line.split()
            if tag != "#SYMVER" or symbol not in requested:
                raise ValueError("Unexpected generated version: " + line)
            generated[symbol] = f"0x{int(crc, 16):08x}"
        if set(generated) != set(requested):
            raise ValueError("Missing generated versions: " + str(obj))
        matched = mismatched = 0
        for symbol, crc in generated.items():
            if symbol in symbols:
                raise ValueError("Duplicate compiled provider: " + symbol)
            expected = dict(sorted(usage[symbol].items()))
            matched += expected.get(crc, 0)
            mismatched += sum(expected.values()) - expected.get(crc, 0)
            symbols[symbol] = {"source": source["kernel_path"], "compiled_crc": crc,
                               "stock_import_crcs_and_counts": expected}
        objects.append({"source": source["kernel_path"], "compared_symbols": len(generated),
                        "matching_imports": matched, "differing_imports": mismatched})
    alternatives = []
    if a.qmi_object:
        for entry in json.loads(QMI_MANIFEST.read_text()):
            path = ROOT / entry["local_path"]
            if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
                raise ValueError("QMI source hash mismatch: " + str(path))
        nm = subprocess.check_output(["nm", "--defined-only", str(a.qmi_object)], text=True)
        exports = {line.split()[-1].removeprefix("__export_symbol_")
                   for line in nm.splitlines() if line.split() and
                   line.split()[-1].startswith("__export_symbol_")}
        requested = sorted(exports & usage.keys())
        proc = subprocess.run([str(generator), "-s", str(a.qmi_object)],
                              input="\n".join(requested) + "\n", capture_output=True, text=True, check=True)
        generated = {}
        for line in proc.stdout.splitlines():
            tag, symbol, crc = line.split()
            if tag != "#SYMVER" or symbol not in requested:
                raise ValueError("Unexpected alternate version: " + line)
            generated[symbol] = f"0x{int(crc, 16):08x}"
        if set(generated) != set(requested):
            raise ValueError("Missing alternate QMI versions")
        for symbol, crc in generated.items():
            expected = dict(sorted(usage[symbol].items()))
            selected = set(expected) == {crc}
            previous = symbols.get(symbol)
            alternatives.append({"symbol": symbol, "compiled_crc": crc, "selected": selected,
                                 "previous": previous, "stock_import_crcs_and_counts": expected})
            if selected:
                symbols[symbol] = {"source": "references/nx809j-qmi-provider/qmi_interface.c",
                                   "compiled_crc": crc, "stock_import_crcs_and_counts": expected}
    modules = []
    for name, versions in sorted(imports.items()):
        matched = sum(symbols[s]["compiled_crc"] == crc for s, crc in versions.items() if s in symbols)
        different = sum(symbols[s]["compiled_crc"] != crc for s, crc in versions.items() if s in symbols)
        modules.append({"module": name, "matching_compiled_imports": matched,
                        "differing_compiled_imports": different,
                        "without_compiled_provider": len(versions) - matched - different})
    report = {"scope": "Selected source-built objects, stable DWARF CRCs. No runtime or ownership proof.",
              "kernel_config_sha256": hashlib.sha256((a.kernel_out / ".config").read_bytes()).hexdigest(),
              "objects": objects, "alternatives": alternatives, "symbols": symbols, "modules": modules}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("Objects", len(objects), "symbols", len(symbols),
          "matching imports", sum(m["matching_compiled_imports"] for m in modules),
          "differing imports", sum(m["differing_compiled_imports"] for m in modules),
          "modules with matches", sum(m["matching_compiled_imports"] > 0 for m in modules))


if __name__ == "__main__":
    main()
