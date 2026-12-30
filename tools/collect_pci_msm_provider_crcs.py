#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Collect documented source-built provider exports used by PCIe MSM."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess

from audit_pci_msm_source_crcs import ROOT, STOCK_SHA

TARGETS = {
    "pcie-pdc": ("pcie_pdc_cfg_irq",),
    "clk-qcom": ("qcom_clk_dump",),
    "pinctrl-msm": ("msm_gpio_mpm_wake_set",),
    "crm-v2": ("crm_dump_regs", "crm_get_device", "crm_read_curr_perf_ol",
               "crm_write_perf_ol", "crm_write_pwr_states"),
    "rproc_qcom_common": ("qcom_register_early_ssr_notifier",),
}
SOURCE_FILES = {
    "pcie-pdc": "pcie-pdc.c", "clk-qcom": "clk-debug.c",
    "pinctrl-msm": "pinctrl-msm.c", "crm-v2": "crm-v2.c",
    "rproc_qcom_common": "qcom_common.c",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads((ROOT / path).read_text())


def collect(stock):
    if digest(stock) != STOCK_SHA:
        raise ValueError("Unexpected PCIe stock module")
    versions = dict((name, crc) for crc, name in (line.split() for line in subprocess.check_output(
        ["modprobe", "--show-modversions", str(stock)], text=True).splitlines()))
    depends = {name.replace("-", "_") for name in subprocess.check_output(
        ["modinfo", "-F", "depends", str(stock)], text=True).strip().split(",")}
    inventory = {}
    for path in ("inventory/vendor_dlkm.csv", "inventory/vendor_boot_only.csv"):
        with (ROOT / path).open(newline="") as stream:
            inventory.update({row["file"].removesuffix(".ko").replace("-", "_"): row["sha256"]
                              for row in csv.DictReader(stream)})
    index = load("validation/strict-provider-upgrades/index.json")
    symbols, providers = {}, {}
    for name, wanted in TARGETS.items():
        if name.replace("-", "_") not in depends:
            raise ValueError("Provider absent from stock dependencies: " + name)
        if name == "rproc_qcom_common":
            report_path = "validation/qcom-q6v5-source-remoteproc/rproc_qcom_common-report.json"
            reference = "references/nx809j-rproc-qcom-common-source-partial"
            source_manifest = reference + "/sources.json"
            kind = "source_built_partial_provider"
        else:
            item = index[name]
            report_path, reference = item["report"], item["reference"]
            if digest(ROOT / report_path) != item["report_sha256"]:
                raise ValueError("Provider report hash mismatch: " + name)
            source_manifest = reference + "/sources.json"
            kind = "source_built_module"
        report = load(report_path)
        if (not report.get("export_versions_match") or
                report["stock_sha256"] != inventory.get(name.replace("-", "_"))):
            raise ValueError("Provider export or inventory mismatch: " + name)
        if kind == "source_built_module" and report.get("state") != "offline_source_match":
            raise ValueError("Provider lacks strict source evidence: " + name)
        sources = load(source_manifest)
        for source in sources:
            if digest(ROOT / source["path"]) != source["sha256"]:
                raise ValueError("Provider source hash mismatch: " + source["path"])
        implementation = [s for s in sources if s["path"].endswith("/" + SOURCE_FILES[name])]
        if len(implementation) != 1:
            raise ValueError("Ambiguous provider implementation: " + name)
        source = implementation[0]
        evidence = {"provider": name, "report": report_path,
                    "report_sha256": digest(ROOT / report_path), "source_record": source_manifest,
                    "source": source["path"], "source_sha256": source["sha256"],
                    "upstream_url": source.get("source_url") or
                    "https://github.com/Coding-BR/NX809J-OpenSource-Drivers/blob/"
                    "11b0f1a7000afabf8c8e830403a1b9f6e553e4cc/" + source["path"],
                    "kind": kind}
        providers[name] = {**evidence, "candidate_sha256": report["candidate_sha256"],
                           "stock_sha256": report["stock_sha256"]}
        for symbol in wanted:
            crc = report["generated_exports"].get(symbol)
            if not crc or crc != report["stock_exports"].get(symbol) or crc != versions.get(symbol):
                raise ValueError("Provider CRC mismatch: " + symbol)
            symbols[symbol] = {"compiled_crc": crc, **evidence}
    return {"stock_sha256": STOCK_SHA, "symbols": symbols, "providers": providers,
            "scope": "Source-built export CRCs. The remoteproc provider remains partial. "
                     "Dependency membership and export matching support ownership inference."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = collect(args.stock)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"provider_source_crc_matches": len(report["symbols"])}))


if __name__ == "__main__":
    main()
