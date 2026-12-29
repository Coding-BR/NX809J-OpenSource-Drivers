#!/usr/bin/env python3
"""Summarize offline PMIC type visibility probes against verified stock modules."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from audit_stock_provider_abis import ROOT, read_versions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--stock-modules", type=Path, required=True)
    a = p.parse_args()
    with (ROOT / "inventory/vendor_dlkm.csv").open(newline="") as f:
        hashes = {r["file"]: r["sha256"] for r in csv.DictReader(f)}
    for name in ("audpkt_ion_dlkm.ko", "qti_pmic_glink.ko"):
        if hashlib.sha256((a.stock_modules / name).read_bytes()).hexdigest() != hashes[name]:
            raise ValueError("Stock hash mismatch: " + name)
    stock = read_versions(a.stock_modules / "audpkt_ion_dlkm.ko", "--show-modversions")
    exports = read_versions(a.stock_modules / "qti_pmic_glink.ko", "--show-exports")
    expected = {"get_device": stock["get_device"], "put_device": stock["put_device"],
                "pmic_register": exports["pmic_glink_register_client"]}
    contexts = {}
    for context in ("driver", "device", "core", "core-providers"):
        versions = {}
        for line in (a.out / (context + ".symver")).read_text().splitlines():
            tag, name, crc = line.split()
            if tag != "#SYMVER":
                raise ValueError(line)
            versions[name.removeprefix("probe_")] = crc
        contexts[context] = versions
    report = {"stock_expected": expected, "compiled": contexts,
              "stock_sha256": {n: hashes[n] for n in ("audpkt_ion_dlkm.ko", "qti_pmic_glink.ko")},
              "limitation": "Probe types are diagnostic. Private kernel headers must not be added to the driver to force CRCs."}
    (a.out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
