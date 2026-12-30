#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Reproduce the pinned public ZTE source comparison using a local checkout."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from compare_ledtrig_functions import inspect

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "validation/nubia-public-review/report.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("checkout", "kernel-source", "kernel-out", "stock-dir", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    report = json.loads(REPORT.read_text())
    revision = report["revision"]
    subprocess.run(["git", "-C", str(args.checkout), "cat-file", "-e", revision + "^{commit}"], check=True)
    args.output.mkdir()
    results = []
    for row in report["modules"]:
        name = row["module"]
        source = subprocess.check_output(["git", "-C", str(args.checkout), "show",
                                          revision + ":" + row["source_path"]])
        if digest(source) != row["source_sha256"]:
            raise SystemExit("Public source hash mismatch: " + name)
        baseline = ROOT / "drivers" / name / (name + ".c")
        if digest(baseline.read_bytes()) != row["baseline_sha256"]:
            raise SystemExit("Baseline source hash mismatch: " + name)
        stock = args.stock_dir / (name + ".ko")
        original = inspect(stock)
        measurements = {}
        for label, data in (("baseline", baseline.read_bytes()), ("public", source)):
            dest = args.output / (label + "-" + name)
            dest.mkdir()
            (dest / (name + ".c")).write_bytes(data)
            for header in baseline.parent.glob("*.h"):
                shutil.copyfile(header, dest / header.name)
            (dest / "Makefile").write_text("obj-m += " + name + ".o\n")
            command = ["make", "-s", "-C", str(args.kernel_source),
                       "O=" + str(args.kernel_out.resolve()), "ARCH=arm64", "LLVM=1",
                       "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
                       "M=" + str(dest.resolve()), name + ".o"]
            with (dest / "build.log").open("w") as log:
                subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
            candidate = inspect(dest / (name + ".o"))
            shared = original.keys() & candidate.keys()
            raw = sum(original[n]["raw_sha256"] == candidate[n]["raw_sha256"] and
                      original[n]["external_branches"] == candidate[n]["external_branches"] for n in shared)
            normalized = sum(original[n]["normalized_internal_calls_sha256"] ==
                             candidate[n]["normalized_internal_calls_sha256"] and
                             original[n]["external_branches"] == candidate[n]["external_branches"] for n in shared)
            measurements[label] = {"common": len(shared), "raw": raw, "normalized": normalized}
        results.append({"module": name, **measurements})
    (args.output / "report.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
