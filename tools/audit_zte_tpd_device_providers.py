#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Combine regenerated kernel CRCs with observed touchscreen module providers."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from collect_zte_tpd_provider_ownership import EXPECTED

ROOT = Path(__file__).resolve().parents[1]
PLAN = "references/nx809j-zte-tpd/device-kernel-crc-plan-20270101.json"
LIVE = "validation/zte-tpd-provider-live-ownership-20270101.json"
REPORTS = {
    "panel_event_notifier": "validation/panel-event-notifier-strict-upgrade-candidate.json",
    "zlog_common": "validation/zlog-common-abi-rebuilt-candidate.json",
    "kmparam": "validation/kmparam-strict-upgrade-candidate.json",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def versions(path, option):
    output = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in output.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock-dir", "kernel-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock = a.stock_dir / "zte_tpd.ko"
    plan = read(ROOT / PLAN)
    kr = read(a.kernel_report)
    live = read(ROOT / LIVE)
    imports = versions(stock, "--show-modversions")
    if (sha(stock) != plan["stock_sha256"] or kr["stock_sha256"] != sha(stock)
            or kr["kernel_config_sha256"] != plan["kernel_config_sha256"] or kr["mismatches"]):
        raise SystemExit("Unexpected kernel CRC report")
    generated = {}
    versions_path = a.kernel_report.with_suffix(".symvers")
    if not versions_path.exists():
        versions_path = a.kernel_report.with_suffix(".tsv")
    for line in versions_path.read_text().splitlines():
        crc, symbol, *_ = line.split("\t")
        generated[symbol] = crc
    kernel = {}
    for obj in plan["objects"]:
        for symbol, crc in obj["symbols"].items():
            if generated.get(symbol) != crc or imports.get(symbol) != crc:
                raise SystemExit("Kernel source CRC mismatch: " + symbol)
            kernel[symbol] = {"crc": crc, "source": obj["source"], "source_sha256": obj["sha256"]}
    if len(kernel) != kr["matching_symbols"]:
        raise SystemExit("Kernel count mismatch")
    if (live["device"] != "NX809J" or live["device_writes"] is not False
            or live["source"] != "/proc/kallsyms" or set(live["symbols"]) != set(EXPECTED)):
        raise SystemExit("Invalid live ownership evidence")
    modules = {}
    for symbol, owner in EXPECTED.items():
        if live["symbols"][symbol] != {"provider": owner, "export_marker": True, "crc_marker": True}:
            raise SystemExit("Unexpected live owner: " + symbol)
        report_path = REPORTS[owner]
        report = read(ROOT / report_path)
        module = a.stock_dir / (owner + ".ko")
        crc = report["generated_exports"][symbol]
        if (sha(module) != report["stock_sha256"] or not report["export_versions_match"]
                or report["stock_exports"][symbol] != crc
                or versions(module, "--show-exports").get(symbol) != crc
                or imports.get(symbol) != crc or symbol in kernel):
            raise SystemExit("Module source CRC mismatch: " + symbol)
        modules[symbol] = {"crc": crc, "provider": owner, "source_report": report_path,
                           "source_report_sha256": sha(ROOT / report_path),
                           "provider_state": report["state"]}
    missing = sorted(imports.keys() - kernel.keys() - modules.keys())
    report = {"stock_sha256": sha(stock), "config_sha256": plan["kernel_config_sha256"],
              "plan_sha256": sha(ROOT / PLAN), "kernel_report_sha256": sha(a.kernel_report),
              "live_ownership_sha256": sha(ROOT / LIVE), "kernel": kernel, "modules": modules,
              "matching_kernel": len(kernel), "matching_module": len(modules),
              "total_stock_imports": len(imports), "unverified": missing,
              "scope": "Source-built CRCs and observed provider ownership. Some providers remain partial. "
                       "This does not establish complete driver equivalence or hardware behavior.",
              "hardware_tested": False}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Verified {len(kernel)} kernel and {len(modules)} module CRCs, {len(missing)} unverified")


if __name__ == "__main__":
    main()
