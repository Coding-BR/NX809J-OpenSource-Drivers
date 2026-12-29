#!/usr/bin/env python3
"""Verify SMMU provider ownership against the local NX809J vendor_boot snapshot."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from audit_stock_provider_abis import read_versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--vendor-boot", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--source-report", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    manifest = json.loads(a.manifest.read_text())
    if manifest["device"]["codename"] != "NX809J":
        raise SystemExit("Unexpected device in vendor_boot manifest")
    entries = {Path(e["path"]).name: e for e in manifest["entries"]}
    imports = read_versions(a.stock, "--show-modversions")
    sources = json.loads(a.source_report.read_text())["symbols"]
    requested = {s: r["compiled_crc"] for s, r in sources.items() if s in imports}
    if not requested or any(imports[s] != crc for s, crc in requested.items()):
        raise SystemExit("Source-built and stock import versions differ")
    deps = set(subprocess.check_output(
        ["modinfo", "-F", "depends", str(a.stock)], text=True).strip().split(","))
    providers, symbols = {}, {}
    for name in ("gh_msgq", "mem_buf_dev", "qcom_dma_heaps"):
        filename = name + ".ko"
        path = a.vendor_boot / filename
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != entries[filename]["sha256"] or name not in deps:
            raise SystemExit("Provider hash or dependency mismatch: " + name)
        exports = read_versions(path, "--show-exports")
        providers[name] = {"sha256": digest}
        for symbol in requested.keys() & exports.keys():
            if symbol in symbols or exports[symbol] != requested[symbol]:
                raise SystemExit("Provider CRC conflict: " + symbol)
            symbols[symbol] = {"provider": name, "crc": exports[symbol]}
    if set(symbols) != set(requested):
        raise SystemExit("Missing provider exports: " + ", ".join(sorted(set(requested) - set(symbols))))
    report = {"scope": "Static NX809J vendor_boot export ownership and CRCs",
              "snapshot_source": manifest["source"],
              "manifest_sha256": hashlib.sha256(a.manifest.read_bytes()).hexdigest(),
              "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
              "providers": providers, "symbols": symbols}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Verified {len(symbols)} exports in {len(providers)} stock providers")


if __name__ == "__main__":
    main()
