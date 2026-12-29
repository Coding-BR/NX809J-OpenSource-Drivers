#!/usr/bin/env python3
"""Verify source-built kernel CRCs for an offline boot-module candidate."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess
from audit_stock_provider_abis import read_versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("manifest", "stock", "kernel-source", "kernel-out", "symvers", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    inventory = p.add_mutually_exclusive_group(required=True)
    inventory.add_argument("--boot-manifest", type=Path)
    inventory.add_argument("--vendor-inventory", type=Path)
    p.add_argument("--source-report", type=Path, action="append", required=True)
    p.add_argument("--module-provider-report", type=Path)
    a = p.parse_args()
    config = json.loads(a.manifest.read_text())
    stock_name = config["module"] + ".ko"
    if a.boot_manifest:
        manifest = json.loads(a.boot_manifest.read_text())
        if manifest["device"]["codename"] != "NX809J":
            raise SystemExit("Unexpected device")
        entry = next(e for e in manifest["entries"] if Path(e["path"]).name == stock_name)
    else:
        with a.vendor_inventory.open(newline="") as stream:
            entry = next(e for e in csv.DictReader(stream) if e["file"] == stock_name)
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("Stock hash mismatch")
    depends = subprocess.check_output(["modinfo", "-F", "depends", str(a.stock)], text=True).strip()
    dependencies = set(filter(None, depends.split(",")))
    if dependencies != set(config.get("module_providers", {})):
        raise SystemExit("Unexpected stock dependencies")
    module_sources = {}
    if dependencies:
        if not a.module_provider_report:
            raise SystemExit("Missing module provider report")
        providers = json.loads(a.module_provider_report.read_text())
        if set(providers) != dependencies:
            raise SystemExit("Module provider set mismatch")
        for provider, entry in providers.items():
            for name, item in entry["exports"].items():
                if name in module_sources:
                    raise SystemExit("Duplicate module export: " + name)
                module_sources[name] = (provider, entry, item)
    sources = {}
    for report in a.source_report:
        for name, item in json.loads(report.read_text())["symbols"].items():
            if name in sources and sources[name]["compiled_crc"] != item["compiled_crc"]:
                raise SystemExit("Conflicting source CRC: " + name)
            sources[name] = item
    generator = a.kernel_out / "scripts/gendwarfksyms/gendwarfksyms"
    for item in config["kernel_sources"]:
        path, names = item["kernel_path"], item["symbols"]
        if hashlib.sha256((a.kernel_source / path).read_bytes()).hexdigest() != item["sha256"]:
            raise SystemExit("Kernel source hash mismatch: " + path)
        if not names:
            continue
        # Kbuild generates a C type-information object for assembly exports.
        suffix = ".gendwarfksyms.o" if Path(path).suffix == ".S" else ".o"
        obj = a.kernel_out / Path(path).with_suffix(suffix)
        proc = subprocess.run([str(generator), "-s", str(obj)], input="\n".join(names) + "\n",
                              text=True, capture_output=True, check=True)
        found = {}
        for line in proc.stdout.splitlines():
            tag, name, crc = line.split()
            if tag != "#SYMVER" or name not in names:
                raise SystemExit("Unexpected generated version: " + line)
            found[name] = {"compiled_crc": f"0x{int(crc, 16):08x}", "source": path}
        if set(found) != set(names):
            raise SystemExit("Missing generated version: " + path)
        for name, item in found.items():
            if name in sources and sources[name]["compiled_crc"] != item["compiled_crc"]:
                raise SystemExit("Conflicting source CRC: " + name)
            sources[name] = item
    imports = read_versions(a.stock, "--show-modversions")
    records, lines = {}, []
    for name, crc in sorted(imports.items()):
        if name in module_sources:
            provider, entry, item = module_sources[name]
            if item["compiled_crc"] != crc:
                raise SystemExit("Module export CRC mismatch: " + name)
            records[name] = {"crc": crc, "source": entry["manifest"],
                             "state": "source_built_module_export",
                             "provider": provider,
                             "provider_implementation_state": entry["implementation_state"]}
            lines.append("\t".join((crc, name, provider, item["kind"], item["namespace"])))
            continue
        if name not in sources or sources[name]["compiled_crc"] != crc:
            raise SystemExit("Unverified import: " + name)
        records[name] = {"crc": crc, "source": sources[name]["source"], "state": "source_built_kernel"}
        lines.append("\t".join((crc, name, "vmlinux", "EXPORT_SYMBOL", "")))
    a.symvers.write_text("\n".join(lines) + "\n")
    counts = {}
    for record in records.values():
        state = record["state"]
        counts[state] = counts.get(state, 0) + 1
    report = {"scope": "Source-built kernel and declared module export CRCs compared with stock imports",
              "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(), "counts": counts,
              "module_provider_states": {name: value["implementation_state"] for name, value in
                                         (providers if dependencies else {}).items()}, "imports": records}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Matched {len(records)} source-built CRCs")


if __name__ == "__main__":
    main()
