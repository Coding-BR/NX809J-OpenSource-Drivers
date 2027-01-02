#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare Kbuild-generated kernel export CRCs with stock module imports.

This is an offline diagnostic. It never loads a module or writes a device.
"""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def command(*args):
    return subprocess.check_output(args, text=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kernel", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("candidate", type=Path)
    ap.add_argument("stock", type=Path)
    ap.add_argument("report", type=Path)
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--build-log", type=Path)
    ap.add_argument("--jobs", type=int, default=1,
                    help="Parallel jobs for Kbuild targets (default: 1 to avoid shared prerequisite races)")
    args = ap.parse_args()
    if args.jobs < 1:
        ap.error("--jobs must be positive")
    kernel, out = args.kernel.resolve(), args.output.resolve()
    imports = {}
    for line in command("modprobe", "--show-modversions", str(args.stock)).splitlines():
        crc, name = line.split()
        imports[name] = crc.lower()
    names = {line.split()[-1] for line in command("llvm-nm", "-u", str(args.candidate)).splitlines() if line.split()}
    stock_names = {line.split()[-1] for line in command("llvm-nm", "-u", str(args.stock)).splitlines() if line.split()}
    candidates = {name: [] for name in names}
    rejected = set()

    def add(name, target, source, sha):
        if name not in names:
            return
        src = kernel / source
        if not src.is_file() or digest(src) != sha:
            rejected.add(source)
            return
        entry = (target, source, sha)
        if entry not in candidates[name]:
            candidates[name].append(entry)

    for manifest in sorted((ROOT / "references").glob("*/kernel-providers.json")):
        for entry in json.loads(manifest.read_text()):
            if "build_target" not in entry:
                continue
            for name in entry.get("symbols", {}):
                add(name, entry["build_target"], entry["kernel_path"], entry["sha256"])
    pinned = json.loads((ROOT / "references/nx809j-kgsl-nubia/kernel-export-candidates.json").read_text())
    for name, paths in pinned["symbols"].items():
        for path in paths:
            add(name, str(Path(path).with_suffix(".o")), path, pinned["files"][path])

    config = (out / ".config").read_text()
    excluded = {"mm/nommu.o"} if "CONFIG_MMU=y" in config.splitlines() else {"mm/mmap.o"}
    targets = sorted({entry[0] for entries in candidates.values() for entry in entries} - excluded)
    build_result = None
    if args.build:
        if not args.build_log:
            ap.error("--build requires --build-log")
        with args.build_log.open("w") as log:
            proc = subprocess.run([
                "make", "-k", "-C", str(kernel), "O=" + str(out), "ARCH=arm64",
                "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
                "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=", "-j" + str(args.jobs), *targets
            ], stdout=log, stderr=subprocess.STDOUT, check=False)
        build_result = proc.returncode

    cache = {}
    for target in targets:
        p = Path(target)
        cmd = out / p.parent / ("." + p.name + ".cmd")
        cache[target] = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-fA-F]+)$", cmd.read_text(errors="replace"), re.M)) if cmd.is_file() else {}
    rows = {}
    for name in sorted(names):
        observations = []
        for target, source, sha in sorted(candidates[name]):
            crc = cache.get(target, {}).get(name)
            if crc:
                observations.append({"target": target, "source": source, "sha256": sha, "crc": crc.lower()})
        expected = imports.get(name)
        if any(x["crc"] == expected for x in observations) and expected:
            status = "match"
        elif observations and expected:
            status = "mismatch"
        elif observations:
            status = "not_in_stock_versions"
        elif candidates[name]:
            status = "no_generated_crc"
        else:
            status = "no_pinned_source"
        rows[name] = {"status": status, "stock_crc": expected, "providers": observations}
    counts = {}
    for row in rows.values():
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    report = {
        "scope": "offline kernel export CRC comparison; not module or hardware validation",
        "candidate_sha256": digest(args.candidate),
        "stock_sha256": digest(args.stock),
        "build_exit_code": build_result,
        "rejected_source_hashes": sorted(rejected),
        "excluded_incompatible_targets": sorted(excluded),
        "counts": counts,
        "stock_imports": len(imports),
        "candidate_undefined": len(names),
        "stock_undefined": len(stock_names),
        "candidate_only_undefined": sorted(names - stock_names),
        "stock_only_undefined": sorted(stock_names - names),
        "stock_imports_not_in_candidate": sorted(set(imports) - names),
        "symbols": rows,
    }
    args.report.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"counts": counts, "build_exit_code": build_result, "targets": len(targets)}, sort_keys=True))
    if build_result:
        raise SystemExit(build_result)


if __name__ == "__main__":
    main()
