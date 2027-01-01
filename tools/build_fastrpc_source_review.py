#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build the FastRPC source candidate twice without touching the device."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PORT = ROOT / "variants/nx809j-fastrpc-port"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def symbols(path, mode):
    lines = subprocess.check_output(["modprobe", mode, str(path)], text=True)
    return {name: crc.lower() for crc, name in (line.split() for line in lines.splitlines())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("kernel", "kernel-out", "stock", "stock-symvers", "output"):
        parser.add_argument("--" + option, type=Path, required=True)
    parser.add_argument("--source-symvers", type=Path, help="Source-generated direct provider table")
    parser.add_argument("--device-config", action="store_true")
    args = parser.parse_args()
    kernel, build, stock, symvers, out = (
        getattr(args, name).resolve() for name in
        ("kernel", "kernel_out", "stock", "stock_symvers", "output")
    )
    plan = json.loads((PORT / "sources.json").read_text())
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output directory without spaces or parentheses")
    for path, expected in ((stock, plan["stock_sha256"]),
                           (symvers, plan["stock_symvers_sha256"]),
                           (build / ".config", "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b" if args.device_config else plan["kernel_config_sha256"]),
                           (PORT / "Kbuild", plan["kbuild_sha256"])):
        if sha(path) != expected:
            raise SystemExit("Input hash differs: " + str(path))
    for name, spec in plan["files"].items():
        if sha(PORT / name) != spec["local_sha256"]:
            raise SystemExit("Source changed: " + name)
    for name, digest in plan["external_headers"].items():
        if sha(ROOT / name) != digest:
            raise SystemExit("External header changed: " + name)
    out.mkdir(parents=True)
    extra = out / "stock-providers.symvers"
    subprocess.run([sys.executable, str(ROOT / "tools/prepare_module_symvers.py"),
                    "--input", str(symvers), "--output", str(extra), "--exclude", str(stock)],
                   check=True)
    expected_imports = symbols(stock, "--show-modversions")
    if args.source_symvers:
        extra = args.source_symvers.resolve()
        rows = [line.split("\t") for line in extra.read_text().splitlines()]
        if (any(len(row) != 5 for row in rows) or len(rows) != len(expected_imports)
                or {row[1]: row[0].lower() for row in rows} != expected_imports):
            raise SystemExit("Source table does not match target imports")
    hashes = []
    for label in ("a", "b"):
        target = out / ("build-" + label)
        shutil.copytree(PORT, target)
        command = ["make", "-j8", "-C", str(kernel), "O=" + str(build),
                   "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1",
                   "M=" + str(target), "NX809J_ROOT=" + str(ROOT),
                   "KCFLAGS=-ffile-prefix-map=" + str(target) + "=../vendor/qcom/opensource/dsp-kernel",
                   "KBUILD_EXTRA_SYMBOLS=" + str(extra), "modules"]
        with (out / ("build-" + label + ".log")).open("w") as log:
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
        module = target / "frpc-adsprpc.ko"
        if symbols(module, "--show-modversions") != expected_imports:
            raise SystemExit("Import versions differ")
        hashes.append(sha(module))
    if hashes[0] != hashes[1]:
        raise SystemExit("Independent builds differ")
    old = symbols(stock, "--show-exports")
    new = symbols(out / "build-a/frpc-adsprpc.ko", "--show-exports")
    differences = {n: {"stock": old.get(n), "candidate": new.get(n)}
                   for n in sorted(old.keys() | new.keys()) if old.get(n) != new.get(n)}
    report = {"stock_sha256": sha(stock), "candidate_sha256": hashes[0],
              "matching_import_crcs": len(expected_imports), "repeat_build_bytes_equal": True,
              "provider_crc_source": "source-generated direct providers" if args.source_symvers else "stock diagnostic symvers",
              "stock_export_count": len(old), "matching_exports": len(set(old) - set(differences)),
              "export_mismatches": differences, "device_test": False, "signed": False}
    (out / "build-report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
