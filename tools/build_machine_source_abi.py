#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build machine_dlkm with source-generated import CRCs, entirely offline.

Provider builds use stock CRCs for their own imports. This verifies the
provider exports needed by machine_dlkm, not their complete dependency trees.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "references/nx809j-machine-dlkm-source-abi"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_hash(root):
    h, count = hashlib.sha256(), 0
    for f in sorted(root.rglob("*")):
        if f.is_file() and (f.suffix in (".c", ".h", ".S", ".inc") or f.name in ("Makefile", "Kbuild")):
            h.update(str(f.relative_to(root)).encode() + b"\0" + sha(f).encode() + b"\n")
            count += 1
    return {"file_count": count, "sha256": h.hexdigest()}


def versions(path, option):
    output = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc.lower() for crc, name in (line.split() for line in output.splitlines())}


def logged(command, log):
    with log.open("w") as stream:
        subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "stock-dir", "stock-symvers", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    kernel, build, stock, symvers, out = (getattr(args, n).resolve() for n in
                                          ("kernel", "kernel_out", "stock_dir", "stock_symvers", "output"))
    if any(c in str(out) for c in " ()"):
        raise SystemExit("Use an output path without spaces or parentheses")
    if out.exists():
        raise SystemExit("Output directory already exists")
    plan = json.loads((PLAN / "audio-provider-plan.json").read_text())
    if sha(stock / "machine_dlkm.ko") != plan["stock_sha256"] or sha(symvers) != plan["stock_symvers_sha256"]:
        raise SystemExit("Unexpected stock inputs")
    if sha(ROOT / "variants/nx809j-machine-dlkm-port/Makefile") != plan["port_makefile_sha256"]:
        raise SystemExit("Machine Makefile changed")
    for name, spec in plan["modules"].items():
        if tree_hash(ROOT / "drivers" / name) != spec["source_tree"]:
            raise SystemExit("Provider source changed: " + name)
        if sha(stock / (spec["module"] + ".ko")) != spec["stock_sha256"]:
            raise SystemExit("Stock provider changed: " + name)
    for path, expected in plan["shared_include_dirs"].items():
        if tree_hash(ROOT / path) != expected:
            raise SystemExit("Shared source changed: " + path)
    out.mkdir(parents=True)
    logged([sys.executable, str(ROOT / "tools/build_machine_kernel_crcs.py"),
            "--kernel", str(kernel), "--build", str(build), "--stock", str(stock / "machine_dlkm.ko"),
            "--plan", str(PLAN / "kernel-crc-plan.json"), "--output", str(out / "kernel-crcs.json")],
           out / "kernel-build.log")
    rows = (out / "kernel-crcs.symvers").read_text().splitlines()
    provider_report = {}
    include_flags = [str(ROOT / path) for path in plan["include_order"]]
    make = ["make", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
            "KBUILD_GENDWARFKSYMS_STABLE=1"]
    for name, spec in plan["modules"].items():
        target = out / "providers" / name
        shutil.copytree(ROOT / "drivers" / name, target)
        with (target / "Makefile").open("a") as f:
            f.write("\nccflags-y += -I$(src) -I$(src)/include -I$(src)/include/uapi/audio\n")
            for path in include_flags:
                f.write("ccflags-y += -I" + path + "\n")
            f.write("ccflags-y += " + " ".join("-D" + d for d in spec["defines"]) + "\n")
        extra = target / "stock-providers.symvers"
        logged([sys.executable, str(ROOT / "tools/prepare_module_symvers.py"), "--input", str(symvers),
                "--output", str(extra), "--exclude", str(stock / (spec["module"] + ".ko"))],
               target / "providers.log")
        logged(make + ["M=" + str(target), "KBUILD_EXTRA_SYMBOLS=" + str(extra),
                       "KBUILD_MODPOST_WARN=1", "modules"], target / "build.log")
        module = target / (spec["module"] + ".ko")
        actual = versions(module, "--show-exports")
        exported = {}
        for line in (target / "Module.symvers").read_text().splitlines():
            crc, symbol, owner, kind, namespace = line.split("\t")
            exported[symbol] = (crc.lower(), kind, namespace)
        for symbol, crc in spec["exports"].items():
            if actual.get(symbol) != crc or exported.get(symbol, (None,))[0] != crc:
                raise SystemExit("Provider export mismatch: " + symbol + " in " + name)
            _, kind, namespace = exported[symbol]
            rows.append("\t".join((crc, symbol, spec["module"], kind, namespace)))
        warnings = [line for line in (target / "build.log").read_text().splitlines()
                    if "WARNING: modpost:" in line]
        provider_report[name] = {"sha256": sha(module), "verified_exports": len(spec["exports"]),
                                 "modpost_warnings": len(warnings),
                                 "warning_symbols": [line.split('"')[1] for line in warnings if '"' in line]}
        print("Verified provider", name, len(spec["exports"]), flush=True)
    combined = out / "source-providers.symvers"
    combined.write_text("\n".join(rows) + "\n")
    expected = versions(stock / "machine_dlkm.ko", "--show-modversions")
    builds = []
    for label in ("a", "b"):
        target = out / ("machine-" + label)
        shutil.copytree(ROOT / "variants/nx809j-machine-dlkm-port", target)
        logged(make + ["M=" + str(target), "NX809J_ROOT=" + str(ROOT),
                       "KCFLAGS=-ffile-prefix-map=" + str(target) + "=nx809j-machine",
                       "KBUILD_EXTRA_SYMBOLS=" + str(combined), "modules"],
               out / ("machine-" + label + ".log"))
        module = target / "machine_dlkm.ko"
        if versions(module, "--show-modversions") != expected:
            raise SystemExit("Final module import CRCs differ")
        builds.append(sha(module))
    if builds[0] != builds[1]:
        raise SystemExit("Independent builds differ")
    report = {"stock_sha256": plan["stock_sha256"], "candidate_sha256": builds[0],
              "kernel_source_crcs": json.loads((out / "kernel-crcs.json").read_text())["matching_symbols"],
              "module_source_crcs": sum(x["verified_exports"] for x in provider_report.values()),
              "matching_import_crcs": len(expected), "repeat_build_bytes_equal": True,
              "providers": provider_report, "provider_imports_use_stock_crcs": True,
              "scope": "All direct import CRCs from source objects. Provider implementations and hardware remain unverified."}
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print("Verified direct import CRCs:", len(expected))


if __name__ == "__main__":
    main()
