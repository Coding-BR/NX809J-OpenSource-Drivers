#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build and verify kernel-side CRC providers from a pinned import plan."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("kernel", "build", "stock", "plan", "output"):
        p.add_argument("--" + arg, type=Path, required=True)
    p.add_argument("--serial-targets", action="store_true", help="Build targets separately with one job to avoid shared Kbuild races")
    p.add_argument("--jobs", type=int, default=8, choices=range(1, 9), help="Kbuild job count")
    a = p.parse_args()
    kernel, build = a.kernel.resolve(), a.build.resolve()
    plan = json.loads(a.plan.read_text())
    if sha(a.stock) != plan["stock_sha256"] or sha(build / ".config") != plan["kernel_config_sha256"]:
        raise SystemExit("Stock module or kernel configuration differs from the plan")
    expected = {n: c.lower() for c, n in (line.split() for line in subprocess.check_output(
        ["modprobe", "--show-modversions", str(a.stock)], text=True).splitlines())}
    for obj in plan["objects"]:
        for key in ("source", "target"):
            path = Path(obj[key])
            if path.is_absolute() or ".." in path.parts:
                raise SystemExit("Invalid kernel path")
        if sha(kernel / obj["source"]) != obj["sha256"]:
            raise SystemExit("Kernel source hash mismatch: " + obj["source"])
        for n, c in obj["symbols"].items():
            if expected.get(n) != c:
                raise SystemExit("Unexpected stock CRC: " + n)
    cmd = ["make", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
           "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
           "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=", f"-j{a.jobs}"]
    targets = [o["target"] for o in plan["objects"]]
    if a.serial_targets:
        cmd[-1] = "-j1"
        for target in targets:
            subprocess.run(cmd + [target], check=True)
    else:
        subprocess.run(cmd + targets, check=True)
    result, mismatches = {}, []
    with tempfile.TemporaryDirectory(prefix="nx809j-kernel-modpost-") as tmp:
        tmp = Path(tmp)
        for obj in plan["objects"]:
            link = tmp / "vmlinux.o"
            if link.is_symlink():
                link.unlink()
            link.symlink_to(build / obj["target"])
            (tmp / ".vmlinux.objs").write_text(str(build / obj["target"]) + "\n")
            subprocess.run([str(build / "scripts/mod/modpost"), "-M", "-m", "-o",
                            "Module.symvers", "vmlinux.o"], cwd=tmp, check=True,
                           stdout=subprocess.DEVNULL)
            rows = {}
            for line in (tmp / "Module.symvers").read_text().splitlines():
                crc, name, owner, kind, namespace = line.split("\t")
                rows[name] = [crc.lower(), name, owner, kind, namespace]
            for name, wanted in obj["symbols"].items():
                row = rows.get(name)
                if row is None or row[0] != wanted:
                    mismatches.append({"symbol": name, "expected": wanted,
                                       "actual": row[0] if row else None, "target": obj["target"]})
                else:
                    result[name] = row
    report = {"stock_sha256": plan["stock_sha256"], "kernel_config_sha256": plan["kernel_config_sha256"],
              "matching_symbols": len(result), "mismatches": mismatches,
              "scope": "Kernel source object CRCs only."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    if mismatches:
        raise SystemExit("Kernel CRC mismatches: " + str(len(mismatches)))
    a.output.with_suffix(".symvers").write_text("".join("\t".join(result[n]) + "\n" for n in sorted(result)))
    print("Verified kernel source CRCs:", len(result))


if __name__ == "__main__":
    main()
