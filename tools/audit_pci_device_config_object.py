#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Review two intermediate PCIe objects without final module linking."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from compare_all_function_symbols import inspect

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "first", "second", "config", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    audit = json.loads((ROOT / "validation/pci-msm-drv-source-crc-audit.json").read_text())
    config = json.loads((ROOT / "validation/kernel-config-device-review-20270101.json").read_text())
    if sha(args.stock) != audit["stock_sha256"]:
        raise SystemExit("Unexpected stock module")
    if sha(args.config) != config["inputs"]["prepared"]["text_sha256"]:
        raise SystemExit("Unexpected prepared configuration")
    stock, candidate = inspect(args.stock), inspect(args.first)
    first, second = sha(args.first), sha(args.second)
    simulation = subprocess.run(
        [sys.executable, str(ROOT / "tools/test_pci_msm_offline.py"),
         "--stock", str(args.stock), "--candidate", str(args.first)],
        text=True, capture_output=True, check=True)
    report = dict(scope="Intermediate object. Raw function bytes precede relocations. "
                        "Simulation covers selected masked writes only.",
                  stock_sha256=sha(args.stock), config_sha256=sha(args.config),
                  first_object_sha256=first, second_object_sha256=second,
                  reproducible=first == second, stock_symbols=sum(stock.values()),
                  candidate_symbols=sum(candidate.values()),
                  matching_raw_symbols=sum((stock & candidate).values()),
                  raw_symbols_match=stock == candidate,
                  emulation=json.loads(simulation.stdout), hardware_tested=False)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("Raw function symbols:", report["matching_raw_symbols"], "/", report["stock_symbols"])
    if not report["reproducible"] or not report["raw_symbols_match"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
