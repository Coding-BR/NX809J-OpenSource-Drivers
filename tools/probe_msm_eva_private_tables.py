#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Test private table visibility in isolated EVA source copies."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

from compare_all_function_symbols import inspect as functions

ROOT = Path(__file__).resolve().parents[1]
PORT = ROOT / "variants/nx809j-msm-eva-port"
TABLES = ("regulator_info", "clock_info", "bus_info", "reset_info",
          "allowed_clock_rates_table", "clock_profile_entry", "subcache_info")
TRIALS = ((), ("clock_info",), ("bus_info",), ("regulator_info",), TABLES)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def forward_tables(text, names):
    for name in names:
        pattern = r"(?m)^struct " + re.escape(name) + r"\s*\{[^}]*\};"
        text, count = re.subn(pattern, "struct " + name + ";", text)
        if count != 1:
            raise ValueError("Expected one definition of " + name)
    return text


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "stock", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    plan = json.loads((PORT / "sources.json").read_text())
    if digest(a.stock) != plan["stock_sha256"] or a.output.exists():
        raise SystemExit("Unexpected stock or output already exists")
    for name, spec in plan["files"].items():
        if digest(PORT / name) != spec["local_sha256"]:
            raise SystemExit("Source changed: " + name)
    exports = subprocess.check_output(["modprobe", "--show-exports", str(a.stock)], text=True)
    target = {n: c for c, n in (line.split() for line in exports.splitlines())}["msm_cvp_open"]
    a.output.mkdir(parents=True)
    results, baseline = [], None
    for names in TRIALS:
        dest = a.output / ("tables" if len(names) > 1 else names[0] if names else "baseline")
        shutil.copytree(PORT, dest)
        header = dest / "msm/eva/msm_cvp_resources.h"
        header.write_text(forward_tables(header.read_text(), names))
        cmd = ["make", "-j8", "-C", str(a.kernel.resolve()), "O=" + str(a.kernel_out.resolve()),
               "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
               "NX809J_ROOT=" + str(ROOT), "M=" + str(dest.resolve()), "msm/eva/msm_cvp_core.o"]
        with (dest / "build.log").open("w") as log:
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
        obj = dest / "msm/eva/msm_cvp_core.o"
        cmd_text = (obj.parent / ".msm_cvp_core.o.cmd").read_text()
        crc = re.search(r"^#SYMVER msm_cvp_open (0x[0-9a-f]+)$", cmd_text, re.M)
        if not crc:
            raise ValueError("Missing generated CRC")
        current = functions(obj)
        if baseline is None:
            baseline = current
        results.append({"forward_declared": list(names), "crc": crc[1],
                        "matches_stock_crc": crc[1] == target,
                        "core_function_bytes_match_baseline": current == baseline})
    print(json.dumps({"stock_sha256": digest(a.stock), "stock_crc": target,
                      "header_sha256": digest(PORT / "msm/eva/msm_cvp_resources.h"),
                      "config_sha256": digest(a.kernel_out / ".config"), "trials": results,
                      "scope": "Isolated source visibility experiments only. No CRC override or device access."},
                     indent=2))


if __name__ == "__main__":
    main()
