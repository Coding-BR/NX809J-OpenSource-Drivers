#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Generate PCIe import CRC evidence from pinned kernel objects."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from audit_pci_msm_source_crcs import STOCK_SHA

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "references/nx809j-pci-msm-kernel-probe/sources.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_sources(kernel, manifest=MANIFEST):
    entries = json.loads(manifest.read_text())
    for entry in entries:
        for source in (entry, *entry.get("included_sources", [])):
            if sha(kernel / source["kernel_path"]) != source["sha256"]:
                raise ValueError("Kernel source hash mismatch: " + source["kernel_path"])
    return entries


def collect(kernel, out, stock, manifest=MANIFEST, stock_sha=STOCK_SHA):
    if sha(stock) != stock_sha:
        raise ValueError("Unexpected stock module")
    entries = verify_sources(kernel, manifest)
    versions = {name: crc for crc, name in (line.split() for line in subprocess.check_output(
        ["modprobe", "--show-modversions", str(stock)], text=True).splitlines())}
    generator = out / "scripts/gendwarfksyms/gendwarfksyms"
    symbols, objects, differences = {}, [], []
    for entry in entries:
        source = entry["kernel_path"]
        obj = out / Path(source).with_suffix(".o")
        nm = subprocess.check_output(["nm", "--defined-only", str(obj)], text=True)
        exports = {line.split()[-1].removeprefix("__export_symbol_") for line in nm.splitlines()
                   if line.split() and line.split()[-1].startswith("__export_symbol_")}
        requested = sorted(exports & set(entry["symbols_requested"]) & versions.keys())
        generated = {}
        type_obj = out / Path(source).with_suffix(".gendwarfksyms.o") if source.endswith(".S") else obj
        if requested:
            result = subprocess.run([str(generator), "-s", str(type_obj)],
                                    input="\n".join(requested) + "\n", text=True,
                                    capture_output=True, check=True)
            for line in result.stdout.splitlines():
                tag, name, crc = line.split()
                if tag != "#SYMVER" or name not in requested:
                    raise ValueError("Unexpected generated version: " + line)
                generated[name] = f"0x{int(crc, 16):08x}"
            if generated.keys() != set(requested):
                raise ValueError("Incomplete generated versions: " + source)
        for name, crc in generated.items():
            if crc != versions[name]:
                differences.append({"symbol": name, "source": source,
                                    "compiled_crc": crc, "stock_crc": versions[name]})
                continue
            if name in symbols:
                raise ValueError("Duplicate matching source export: " + name)
            symbols[name] = {"compiled_crc": crc, "source": source,
                             "kind": entry.get("kind", "source_built_kernel")}
        record = {"source": source, "source_sha256": entry["sha256"],
                  "object_sha256": sha(obj), "generated_exports": len(generated),
                  "extra_cflags": entry.get("extra_cflags", [])}
        if type_obj != obj:
            record["type_object_sha256"] = sha(type_obj)
        objects.append(record)
    return {"scope": "Local source-built kernel objects. Matching CRCs do not prove runtime behavior.",
            "stock_sha256": stock_sha, "kernel_config_sha256": sha(out / ".config"),
            "source_manifest_sha256": sha(manifest), "symbols": symbols,
            "objects": objects, "differences": differences}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kernel-source", type=Path, required=True)
    parser.add_argument("--kernel-out", type=Path)
    parser.add_argument("--stock", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--stock-sha", default=STOCK_SHA)
    args = parser.parse_args()
    if args.verify_only:
        verify_sources(args.kernel_source, args.manifest)
        return
    if not all((args.kernel_out, args.stock, args.output)):
        parser.error("--kernel-out, --stock and --output are required")
    result = collect(args.kernel_source, args.kernel_out, args.stock, args.manifest, args.stock_sha)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(f"Matching source CRCs: {len(result['symbols'])}")


if __name__ == "__main__":
    main()
