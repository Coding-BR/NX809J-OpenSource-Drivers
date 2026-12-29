#!/usr/bin/env python3
"""Prepare IPC logging link versions from verified source and stock provider CRCs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from audit_stock_provider_abis import ROOT, read_versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--vendor-boot", type=Path, required=True)
    p.add_argument("--boot-manifest", type=Path, required=True)
    p.add_argument("--source-report", type=Path, action="append", required=True)
    p.add_argument("--symvers", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    manifest = json.loads(a.boot_manifest.read_text())
    if manifest["device"]["codename"] != "NX809J":
        raise SystemExit("Unexpected device")
    entries = {Path(e["path"]).name: e for e in manifest["entries"]}
    for name in ("qcom_ipc_logging.ko", "minidump.ko"):
        digest = hashlib.sha256((a.vendor_boot / name).read_bytes()).hexdigest()
        if digest != entries[name]["sha256"]:
            raise SystemExit("Stock hash mismatch: " + name)
    stock = a.vendor_boot / "qcom_ipc_logging.ko"
    deps = subprocess.check_output(["modinfo", "-F", "depends", str(stock)], text=True).strip()
    if deps != "minidump":
        raise SystemExit("Unexpected stock dependencies: " + deps)
    imports = read_versions(stock, "--show-modversions")
    minidump = read_versions(a.vendor_boot / "minidump.ko", "--show-exports")
    sources = {}
    for path in a.source_report:
        for symbol, item in json.loads(path.read_text())["symbols"].items():
            if symbol in sources and sources[symbol]["compiled_crc"] != item["compiled_crc"]:
                raise SystemExit("Conflicting source versions: " + symbol)
            sources[symbol] = item
    records, lines = {}, []
    for symbol, crc in sorted(imports.items()):
        if symbol in minidump:
            if minidump[symbol] != crc:
                raise SystemExit("Minidump CRC mismatch: " + symbol)
            owner, source, state = "minidump", "minidump", "stock_provider"
        elif symbol in sources:
            item = sources[symbol]
            if item["compiled_crc"] != crc:
                raise SystemExit("Source CRC mismatch: " + symbol)
            owner, source, state = "vmlinux", item["source"], "source_built_kernel"
        else:
            raise SystemExit("Unverified import: " + symbol)
        records[symbol] = {"crc": crc, "state": state, "source": source}
        lines.append("\t".join((crc, symbol, owner, "EXPORT_SYMBOL", "")))
    a.symvers.write_text("\n".join(lines) + "\n")
    report = {"scope": "Static link versions; kernel ownership follows the prepared source tree",
              "stock_sha256": entries["qcom_ipc_logging.ko"]["sha256"],
              "minidump_sha256": entries["minidump.ko"]["sha256"],
              "counts": {state: sum(r["state"] == state for r in records.values())
                         for state in ("source_built_kernel", "stock_provider")},
              "imports": records}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
