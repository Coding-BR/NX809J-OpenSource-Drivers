#!/usr/bin/env python3
"""Audit the union of verified NX809J vendor_dlkm and vendor_boot module snapshots."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
from audit_stock_provider_abis import ROOT, read_versions


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vendor-dlkm", type=Path, required=True)
    parser.add_argument("--vendor-boot", type=Path, required=True)
    parser.add_argument("--boot-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--inventory-output", type=Path, required=True)
    args = parser.parse_args()
    boot = json.loads(args.boot_manifest.read_text())
    if boot["device"]["codename"] != "NX809J":
        raise SystemExit("Unexpected vendor_boot device")
    with (ROOT / "inventory/vendor_dlkm.csv").open(newline="") as stream:
        vendor_rows = list(csv.DictReader(stream))
    boot_rows = [e for e in boot["entries"] if e["path"].endswith(".ko")]
    if len(boot_rows) != boot["module_count"]:
        raise SystemExit("vendor_boot module count mismatch")
    modules = {}
    for row in vendor_rows:
        name = row["file"]
        if Path(name).name != name or name in modules:
            raise SystemExit("Invalid vendor_dlkm name: " + name)
        path = args.vendor_dlkm / name
        if digest(path) != row["sha256"]:
            raise SystemExit("vendor_dlkm hash mismatch: " + name)
        modules[name] = {"path": path, "sha256": row["sha256"], "partition": "vendor_dlkm"}
    overlap = 0
    extra = []
    for row in boot_rows:
        name = Path(row["path"]).name
        path = args.vendor_boot / name
        if digest(path) != row["sha256"]:
            raise SystemExit("vendor_boot hash mismatch: " + name)
        if name in modules:
            if modules[name]["sha256"] != row["sha256"]:
                raise SystemExit("Same name with different content: " + name)
            overlap += 1
        else:
            modules[name] = {"path": path, "sha256": row["sha256"], "partition": "vendor_boot_only"}
            extra.append({"file": name, "sha256": row["sha256"]})
    with args.inventory_output.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=("file", "sha256"), lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(extra, key=lambda r: r["file"]))
    exports = defaultdict(list)
    imports = {}
    for name, module in modules.items():
        for symbol, crc in read_versions(module["path"], "--show-exports").items():
            exports[symbol].append({"module": name, "crc": crc})
        imports[name] = read_versions(module["path"], "--show-modversions")
    totals = Counter()
    summaries, new_links = [], []
    for name, module in sorted(modules.items()):
        counts = Counter()
        for symbol, crc in sorted(imports[name].items()):
            owners = [e for e in exports.get(symbol, []) if e["module"] != name]
            if not owners:
                state = "no_module_export"
            elif len(owners) > 1:
                state = "ambiguous_module_export"
            elif owners[0]["crc"] != crc:
                state = "conflicting_module_export"
            elif modules[owners[0]["module"]]["partition"] == "vendor_boot_only":
                state = "matching_boot_only"
                new_links.append({"consumer": name, "symbol": symbol, "crc": crc,
                                  "provider": owners[0]["module"]})
            else:
                state = "matching_vendor_dlkm"
            counts[state] += 1
        totals.update(counts)
        summaries.append({"module": name, "partition": module["partition"],
                          "sha256": module["sha256"], "imports": len(imports[name]),
                          "counts": dict(sorted(counts.items()))})
    report = {"scope": "Static union of matching NX809J module snapshots. Missing exports may be built into the kernel.",
              "boot_manifest_sha256": digest(args.boot_manifest), "boot_source": boot["source"],
              "vendor_dlkm_count": len(vendor_rows), "vendor_boot_count": len(boot_rows),
              "identical_overlap": overlap, "unique_modules": len(modules),
              "boot_only_count": len(extra), "totals": dict(sorted(totals.items())),
              "modules": summaries, "boot_only_provider_links": new_links}
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("unique_modules", "identical_overlap",
                                              "boot_only_count", "totals")}, sort_keys=True))


if __name__ == "__main__":
    main()
