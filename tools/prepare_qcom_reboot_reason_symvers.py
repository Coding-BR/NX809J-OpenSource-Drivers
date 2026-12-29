#!/usr/bin/env python3
"""Verify source-built kernel CRCs for the Qualcomm reboot reason module."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from audit_stock_provider_abis import read_versions

PROVIDERS = {
    "drivers/nvmem/core.c": ("nvmem_cell_get", "nvmem_cell_write"),
    "kernel/reboot.c": ("register_reboot_notifier", "unregister_reboot_notifier"),
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "boot-manifest", "kernel-source", "kernel-out", "kernel-providers", "symvers", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--source-report", type=Path, action="append", required=True)
    a = p.parse_args()
    manifest = json.loads(a.boot_manifest.read_text())
    if manifest["device"]["codename"] != "NX809J":
        raise SystemExit("Unexpected device")
    entry = next(e for e in manifest["entries"] if Path(e["path"]).name == "qcom-reboot-reason.ko")
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("Stock hash mismatch")
    if subprocess.check_output(["modinfo", "-F", "depends", str(a.stock)], text=True).strip():
        raise SystemExit("Unexpected stock dependencies")
    sources = {}
    for report in a.source_report:
        for name, item in json.loads(report.read_text())["symbols"].items():
            if name in sources and sources[name]["compiled_crc"] != item["compiled_crc"]:
                raise SystemExit("Conflicting source CRC: " + name)
            sources[name] = item
    generator = a.kernel_out / "scripts/gendwarfksyms/gendwarfksyms"
    for item in json.loads(a.kernel_providers.read_text()):
        path = item["kernel_path"]
        if hashlib.sha256((a.kernel_source / path).read_bytes()).hexdigest() != item["sha256"]:
            raise SystemExit("Kernel source hash mismatch: " + path)
        if path not in PROVIDERS:
            continue
        names = PROVIDERS[path]
        obj = a.kernel_out / Path(path).with_suffix(".o")
        proc = subprocess.run([str(generator), "-s", str(obj)], input="\n".join(names) + "\n",
                              text=True, capture_output=True, check=True)
        found = {}
        for line in proc.stdout.splitlines():
            tag, name, crc = line.split()
            if tag != "#SYMVER" or name not in names:
                raise SystemExit("Unexpected generated version: " + path)
            found[name] = {"compiled_crc": f"0x{int(crc, 16):08x}", "source": path}
        if set(found) != set(names):
            raise SystemExit("Missing generated version: " + path)
        sources.update(found)
    imports = read_versions(a.stock, "--show-modversions")
    records, lines = {}, []
    for name, crc in sorted(imports.items()):
        if name not in sources or sources[name]["compiled_crc"] != crc:
            raise SystemExit("Unverified import: " + name)
        records[name] = {"crc": crc, "source": sources[name]["source"], "state": "source_built_kernel"}
        lines.append("\t".join((crc, name, "vmlinux", "EXPORT_SYMBOL", "")))
    a.symvers.write_text("\n".join(lines) + "\n")
    report = {"scope": "Source-built kernel CRCs compared with stock reboot reason imports",
              "stock_sha256": entry["sha256"], "counts": {"source_built_kernel": len(records)}, "imports": records}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Matched {len(records)} source-built kernel CRCs")


if __name__ == "__main__":
    main()
