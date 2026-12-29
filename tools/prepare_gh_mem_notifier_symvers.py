#!/usr/bin/env python3
"""Verify kernel CRCs and source-probed Gunyah resource manager exports."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from audit_stock_provider_abis import read_versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("vendor-boot", "boot-manifest", "kernel-out", "probe", "symvers", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--source-report", type=Path, action="append", required=True)
    a = p.parse_args()
    manifest = json.loads(a.boot_manifest.read_text())
    if manifest["device"]["codename"] != "NX809J":
        raise SystemExit("Unexpected device")
    entries = {Path(e["path"]).name: e for e in manifest["entries"]}
    for name in ("gh_mem_notifier.ko", "gh_rm_drv.ko"):
        if hashlib.sha256((a.vendor_boot / name).read_bytes()).hexdigest() != entries[name]["sha256"]:
            raise SystemExit("Stock hash mismatch: " + name)
    stock = a.vendor_boot / "gh_mem_notifier.ko"
    if subprocess.check_output(["modinfo", "-F", "depends", str(stock)], text=True).strip() != "gh_rm_drv":
        raise SystemExit("Unexpected stock dependencies")
    imports = read_versions(stock, "--show-modversions")
    exports = read_versions(a.vendor_boot / "gh_rm_drv.ko", "--show-exports")
    names = ("gh_rm_register_notifier", "gh_rm_unregister_notifier")
    generator = a.kernel_out / "scripts/gendwarfksyms/gendwarfksyms"
    result = subprocess.run([str(generator), "-s", str(a.probe)], input="\n".join(names) + "\n",
                            text=True, capture_output=True, check=True)
    probe = {}
    for line in result.stdout.splitlines():
        tag, name, crc = line.split()
        if tag != "#SYMVER" or name not in names:
            raise SystemExit("Unexpected probe version: " + line)
        probe[name] = f"0x{int(crc, 16):08x}"
    if set(probe) != set(names):
        raise SystemExit("Missing probe version")
    sources = {}
    for path in a.source_report:
        for name, item in json.loads(path.read_text())["symbols"].items():
            if name in sources and sources[name]["compiled_crc"] != item["compiled_crc"]:
                raise SystemExit("Conflicting source CRC: " + name)
            sources[name] = item
    records, lines = {}, []
    for name, crc in sorted(imports.items()):
        if name in names:
            if probe[name] != crc or exports.get(name) != crc:
                raise SystemExit("Gunyah provider CRC mismatch: " + name)
            owner, source, state = "gh_rm_drv", "drivers/virt/gunyah/gh_rm_core.c", "source_probe_and_stock_provider"
        elif name in sources and sources[name]["compiled_crc"] == crc:
            owner, source, state = "vmlinux", sources[name]["source"], "source_built_kernel"
        else:
            raise SystemExit("Unverified import: " + name)
        records[name] = {"crc": crc, "owner": owner, "source": source, "state": state}
        lines.append("\t".join((crc, name, owner, "EXPORT_SYMBOL", "")))
    a.symvers.write_text("\n".join(lines) + "\n")
    counts = {state: sum(r["state"] == state for r in records.values())
              for state in ("source_built_kernel", "source_probe_and_stock_provider")}
    report = {"scope": "Kernel objects and isolated source functions checked against stock provider exports",
              "stock_sha256": entries["gh_mem_notifier.ko"]["sha256"],
              "gh_rm_drv_sha256": entries["gh_rm_drv.ko"]["sha256"], "counts": counts, "imports": records}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
