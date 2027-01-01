#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Recheck PCIe kernel-provider CRCs against source objects built with device config."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "validation/pci-msm-drv-source-crc-audit.json"
CONFIG = ROOT / "validation/kernel-config-device-review-20270101.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "pci-out", "generic-out", "stock", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    audit = json.loads(AUDIT.read_text())
    config = json.loads(CONFIG.read_text())["inputs"]["prepared"]["text_sha256"]
    if sha(args.stock) != audit["stock_sha256"]:
        raise SystemExit("Unexpected stock module")
    for out in (args.pci_out, args.generic_out):
        if sha(out / ".config") != config:
            raise SystemExit("Kernel configuration differs from reviewed preparation")
    versions = dict((name, crc.lower()) for crc, name in (
        line.split() for line in subprocess.check_output(
            ["modprobe", "--show-modversions", str(args.stock)], text=True).splitlines()))
    groups = defaultdict(dict)
    for name, row in audit["matched"].items():
        if row["kind"] not in ("source_built_kernel", "source_built_provider_object"):
            continue
        source = row["source"]
        path = Path(source)
        if path.is_absolute() or ".." in path.parts:
            raise SystemExit("Invalid source path")
        if sha(args.kernel_source / path) != row["source_sha256"]:
            raise SystemExit("Source hash mismatch: " + source)
        if versions.get(name) != row["crc"]:
            raise SystemExit("Stock CRC mismatch: " + name)
        tree = "pci" if row["report"] == "validation/pci-msm-kernel-source-abis.json" else "generic"
        groups[(tree, source)][name] = row
    symbols, objects, differences = {}, [], []
    for (tree, source), entries in sorted(groups.items()):
        out = args.pci_out if tree == "pci" else args.generic_out
        path = Path(source)
        obj = out / path.with_suffix(".gendwarfksyms.o" if path.suffix == ".S" else ".o")
        generator = out / "scripts/gendwarfksyms/gendwarfksyms"
        result = subprocess.run([str(generator), "-s", str(obj)],
                                input="\n".join(sorted(entries)) + "\n",
                                text=True, capture_output=True, check=True)
        generated = {}
        for line in result.stdout.splitlines():
            tag, name, crc = line.split()
            if tag != "#SYMVER" or name not in entries:
                raise SystemExit("Unexpected generated version: " + line)
            generated[name] = f"0x{int(crc, 16):08x}"
        if generated.keys() != entries.keys():
            raise SystemExit("Incomplete generated versions: " + source)
        objects.append(dict(source=source, source_sha256=sha(args.kernel_source / path),
                            object_sha256=sha(obj), build_tree=tree))
        for name, crc in generated.items():
            symbols[name] = dict(source=source, compiled_crc=crc, stock_crc=versions[name])
            if crc != versions[name]:
                differences.append(name)
    report = dict(scope="Source-built kernel CRCs only; other providers and runtime are excluded.",
                  stock_sha256=sha(args.stock), kernel_config_sha256=config,
                  prior_audit_sha256=sha(AUDIT), objects=objects, symbols=symbols,
                  differences=sorted(differences), matching_symbols=len(symbols)-len(differences))
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Matching source-built kernel CRCs: {report['matching_symbols']}/{len(symbols)}")
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
