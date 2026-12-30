#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile the pinned OnePlus Awinic source offline and compare its object."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "references/nx809j-haptic-86938-oneplus-probe/sources.json"
STOCK_SHA = "05e946134e27ef741fcbb67cdb2dcc93bf9a75f439fa341178459c3e8825187e"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def prepare_sources(cache, target, download=False):
    entries = json.loads(MANIFEST.read_text())
    for entry in entries:
        relative = Path(entry["path"])
        source = cache / relative
        if not source.exists() and download:
            with urllib.request.urlopen(entry["url"], timeout=45) as response:
                data = response.read()
            if sha(data) != entry["sha256"]:
                raise ValueError("Downloaded source hash mismatch: " + str(relative))
            source.parent.mkdir(parents=True, exist_ok=True)
            source.write_bytes(data)
        data = source.read_bytes()
        if sha(data) != entry["sha256"]:
            raise ValueError("Source hash mismatch: " + str(relative))
        # Match the upstream CRLF normalization and map the chip-family symbol
        # spelling for comparison with the stock aw8693x symbols.
        data = data.replace(b"\r", b"")
        if relative.parts[0] == "aw_haptic":
            data = data.replace(b"aw8693xs", b"aw8693x")
        dest = target / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    module = target / "aw_haptic"
    (module / "Makefile").write_text(
        "obj-m += haptic_86938.o\n"
        "haptic_86938-y := haptic_hv.o aw8693xs.o aw8692x.o aw869xx.o\n"
        "ccflags-y += -DOPLUS_FEATURE_CHG_BASIC\n")
    return module


def undefined(path):
    output = subprocess.check_output(["nm", "-u", str(path)], text=True)
    return {line.split()[-1] for line in output.splitlines()} - {"__this_module"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock", "test-python", "source-cache", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--download", action="store_true", help="Fetch missing pinned source files")
    a = parser.parse_args()
    if sha(a.stock.read_bytes()) != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    out = a.output.resolve()
    out.mkdir()
    module = prepare_sources(a.source_cache.resolve(), out / "src", a.download)
    kernel_out = out / "kernel-out"
    shutil.copytree(a.kernel_out, kernel_out, symlinks=True)
    command = ["make", "-C", str(a.kernel_source.resolve()), "O=" + str(kernel_out),
               "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1",
               "KBUILD_SYMTYPES=1", "CONFIG_DEBUG_INFO_BTF=",
               "CONFIG_DEBUG_INFO_BTF_MODULES=", "M=" + str(module), "haptic_86938.o"]
    with (out / "build.log").open("w") as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    candidate = module / "haptic_86938.o"
    with (out / "functions.json").open("w") as stream:
        subprocess.run([str(a.test_python.absolute()), str(ROOT / "tools/compare_ledtrig_functions.py"),
                        "--stock", str(a.stock.resolve()), "--candidate", str(candidate)],
                       stdout=stream, check=True)
    functions = json.loads((out / "functions.json").read_text())
    shared = [v for v in functions.values() if v["stock"] and v["candidate"]]
    def matches(field):
        return sum(v["direct_external_branches_match"] and v["stock"][field] == v["candidate"][field]
                   for v in shared)
    old, new = undefined(a.stock), undefined(candidate)
    report = {
        "state": "source_probe_only", "module_built": False, "device_test": False,
        "stock_sha256": STOCK_SHA, "candidate_object_sha256": sha(candidate.read_bytes()),
        "stock_functions": sum(bool(v["stock"]) for v in functions.values()),
        "candidate_functions": sum(bool(v["candidate"]) for v in functions.values()),
        "shared_function_names": len(shared), "raw_matches": matches("raw_sha256"),
        "normalized_matches": matches("normalized_internal_calls_sha256"),
        "stock_only_import_names": sorted(old - new), "candidate_only_import_names": sorted(new - old),
        "scope": "Object probe includes other Awinic chips and Oplus integration. Chip-family symbols are renamed for comparison. No module CRC or runtime validation.",
    }
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("state", "shared_function_names", "raw_matches", "normalized_matches")}))


if __name__ == "__main__":
    main()
