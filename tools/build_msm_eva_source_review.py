#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build the offline msm-eva candidate twice with pinned source inputs."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PORT = ROOT / "variants/nx809j-msm-eva-port"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def symbols(path, mode):
    lines = subprocess.check_output(["modprobe", mode, str(path)], text=True)
    return {name: crc.lower() for crc, name in (line.split() for line in lines.splitlines())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("kernel", "kernel-out", "stock", "stock-symvers", "output"):
        parser.add_argument("--" + option, type=Path, required=True)
    parser.add_argument("--source-symvers", type=Path, help="Verified source-built direct providers")
    parser.add_argument("--device-config", action="store_true", help="Use the reviewed device configuration")
    args = parser.parse_args()
    kernel, build, stock, symvers, out = (getattr(args, name).resolve() for name in
                                         ("kernel", "kernel_out", "stock", "stock_symvers", "output"))
    plan = json.loads((PORT / "sources.json").read_text())
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output directory without spaces or parentheses")
    if sha(stock) != plan["stock_sha256"] or sha(symvers) != plan["stock_symvers_sha256"]:
        raise SystemExit("Stock inputs differ from the recorded inputs")
    expected_config = ("693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"
                       if args.device_config else plan["kernel_config_sha256"])
    if sha(build / ".config") != expected_config:
        raise SystemExit("Kernel configuration differs")
    for name, spec in plan["files"].items():
        if sha(PORT / name) != spec["local_sha256"]:
            raise SystemExit("Source changed: " + name)
    for name, digest in plan["external_headers"].items():
        if sha(ROOT / name) != digest:
            raise SystemExit("External header changed: " + name)
    if sha(PORT / "Kbuild") != plan["kbuild_sha256"]:
        raise SystemExit("Kbuild changed")
    out.mkdir(parents=True)
    extra = out / "stock-providers.symvers"
    if not args.source_symvers:
        subprocess.run(["python3", str(ROOT / "tools/prepare_module_symvers.py"),
                    "--input", str(symvers), "--output", str(extra), "--exclude", str(stock)], check=True)
    if args.source_symvers:
        extra = args.source_symvers.resolve()
    expected = symbols(stock, "--show-modversions")
    hashes = []
    for label in ("a", "b"):
        target = out / ("build-" + label)
        shutil.copytree(PORT, target)
        command = ["make", "-j8", "-C", str(kernel), "O=" + str(build),
                   "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1",
                   "M=" + str(target), "NX809J_ROOT=" + str(ROOT),
                   "KCFLAGS=-ffile-prefix-map=" + str(target) + "=../vendor/qcom/opensource/eva-kernel",
                   "KBUILD_EXTRA_SYMBOLS=" + str(extra), "modules"]
        with (out / ("build-" + label + ".log")).open("w") as log:
            subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
        module = target / "msm-eva.ko"
        if symbols(module, "--show-modversions") != expected:
            raise SystemExit("Import versions differ")
        hashes.append(sha(module))
    if hashes[0] != hashes[1]:
        raise SystemExit("Independent builds differ")
    old_exports = symbols(stock, "--show-exports")
    new_exports = symbols(out / "build-a/msm-eva.ko", "--show-exports")
    mismatches = {n: {"stock": old_exports.get(n), "candidate": new_exports.get(n)}
                  for n in sorted(old_exports.keys() | new_exports.keys())
                  if old_exports.get(n) != new_exports.get(n)}
    report = {"stock_sha256": sha(stock), "candidate_sha256": hashes[0],
              "matching_import_crcs": len(expected), "repeat_build_bytes_equal": True,
              "provider_crc_source": "source-built direct providers" if args.source_symvers else "stock diagnostic symvers",
              "matching_exports": len(old_exports) - len(set(old_exports) & set(mismatches)),
              "stock_export_count": len(old_exports), "export_mismatches": mismatches,
              "device_test": False}
    (out / "build-report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
