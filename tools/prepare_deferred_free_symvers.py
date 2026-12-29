#!/usr/bin/env python3
"""Verify deferred-free helper link CRCs and record the unresolved scheduler CRC."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from audit_stock_provider_abis import read_versions

PROVIDERS = {
    "kernel/kthread.c": ("kthread_create_on_node", "kthread_stop"),
    "kernel/sched/syscalls.c": ("sched_set_normal",),
    "mm/shrinker.c": ("shrinker_alloc", "shrinker_register"),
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
    entry = next(e for e in manifest["entries"] if Path(e["path"]).name == "deferred-free-helper.ko")
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("Stock hash mismatch")
    if subprocess.check_output(["modinfo", "-F", "depends", str(a.stock)], text=True).strip():
        raise SystemExit("Unexpected stock dependencies")
    imports = read_versions(a.stock, "--show-modversions")
    sources = {}
    for path in a.source_report:
        for name, item in json.loads(path.read_text())["symbols"].items():
            if name in sources and sources[name]["compiled_crc"] != item["compiled_crc"]:
                raise SystemExit("Conflicting source CRC: " + name)
            sources[name] = item
    generator = a.kernel_out / "scripts/gendwarfksyms/gendwarfksyms"
    for item in json.loads(a.kernel_providers.read_text()):
        path = item["kernel_path"]
        if hashlib.sha256((a.kernel_source / path).read_bytes()).hexdigest() != item["sha256"]:
            raise SystemExit("Kernel source hash mismatch: " + path)
        names = PROVIDERS[path]
        obj = a.kernel_out / Path(path).with_suffix(".o")
        result = subprocess.run([str(generator), "-s", str(obj)], input="\n".join(names) + "\n",
                                text=True, capture_output=True, check=True)
        found = {}
        for line in result.stdout.splitlines():
            tag, name, crc = line.split()
            if tag != "#SYMVER" or name not in names:
                raise SystemExit("Unexpected generated CRC: " + line)
            found[name] = f"0x{int(crc, 16):08x}"
        if set(found) != set(names):
            raise SystemExit("Missing generated CRC: " + path)
        for name, crc in found.items():
            sources[name] = {"compiled_crc": crc, "source": path}
    records, lines = {}, []
    for name, crc in sorted(imports.items()):
        item = sources.get(name)
        if item and item["compiled_crc"] == crc:
            record = {"crc": crc, "source": item["source"], "state": "source_built_kernel"}
        elif (name == "sched_set_normal" and item and item["compiled_crc"] == "0x6f137c35"
              and crc == "0x22433bac"):
            record = {"crc": crc, "source": item["source"], "compiled_crc": item["compiled_crc"],
                      "state": "stock_crc_source_mismatch"}
        else:
            raise SystemExit("Unverified import: " + name)
        records[name] = record
        lines.append("\t".join((crc, name, "vmlinux", "EXPORT_SYMBOL", "")))
    a.symvers.write_text("\n".join(lines) + "\n")
    counts = {state: sum(r["state"] == state for r in records.values())
              for state in ("source_built_kernel", "stock_crc_source_mismatch")}
    report = {"scope": "Static link versions. The scheduler CRC remains sourced from stock.",
              "stock_sha256": entry["sha256"], "counts": counts, "imports": records}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
