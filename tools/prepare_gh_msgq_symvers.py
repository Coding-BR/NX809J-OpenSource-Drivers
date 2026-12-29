#!/usr/bin/env python3
"""Prepare gh_msgq link versions from verified source-built kernel objects."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from audit_stock_provider_abis import read_versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "boot-manifest", "kernel-source", "kernel-out", "kernel-provider",
                 "symvers", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--source-report", type=Path, action="append", required=True)
    a = p.parse_args()
    manifest = json.loads(a.boot_manifest.read_text())
    if manifest["device"]["codename"] != "NX809J":
        raise SystemExit("Unexpected device")
    entry = next(e for e in manifest["entries"] if Path(e["path"]).name == "gh_msgq.ko")
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("Stock hash mismatch")
    if subprocess.check_output(["modinfo", "-F", "depends", str(a.stock)], text=True).strip():
        raise SystemExit("Unexpected stock dependencies")
    provider = json.loads(a.kernel_provider.read_text())
    source = a.kernel_source / provider["kernel_path"]
    if hashlib.sha256(source.read_bytes()).hexdigest() != provider["sha256"]:
        raise SystemExit("Kernel provider source hash mismatch")
    obj = a.kernel_out / Path(provider["kernel_path"]).with_suffix(".o")
    generator = a.kernel_out / "scripts/gendwarfksyms/gendwarfksyms"
    result = subprocess.run([str(generator), "-s", str(obj)], input="kasprintf\n",
                            text=True, capture_output=True, check=True)
    tag, symbol, crc = result.stdout.split()
    if (tag, symbol) != ("#SYMVER", "kasprintf"):
        raise SystemExit("Unexpected generated version")
    sources = {"kasprintf": {"compiled_crc": f"0x{int(crc, 16):08x}",
                             "source": provider["kernel_path"]}}
    for path in a.source_report:
        for name, item in json.loads(path.read_text())["symbols"].items():
            if name in sources and sources[name]["compiled_crc"] != item["compiled_crc"]:
                raise SystemExit("Conflicting source CRC: " + name)
            sources[name] = item
    imports = read_versions(a.stock, "--show-modversions")
    records, lines = {}, []
    for name, crc in sorted(imports.items()):
        if name not in sources or sources[name]["compiled_crc"] != crc:
            raise SystemExit("Unverified import: " + name)
        records[name] = {"crc": crc, "source": sources[name]["source"], "state": "source_built_kernel"}
        lines.append("\t".join((crc, name, "vmlinux", "EXPORT_SYMBOL", "")))
    a.symvers.write_text("\n".join(lines) + "\n")
    report = {"scope": "Source-built kernel CRCs compared with stock gh_msgq imports",
              "stock_sha256": entry["sha256"], "counts": {"source_built_kernel": len(records)},
              "imports": records}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Matched {len(records)} source-built kernel CRCs")


if __name__ == "__main__":
    main()
