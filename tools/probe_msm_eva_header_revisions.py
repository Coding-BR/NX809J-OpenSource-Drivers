#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build isolated EVA core objects with pinned alternative internal headers."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
PORT = ROOT / "variants/nx809j-msm-eva-port"
PLAN = ROOT / "references/nx809j-msm-eva-header-probes.json"
HEADER = Path("msm/eva/msm_cvp_internal.h")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "stock", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    kernel, build, stock, out = (getattr(a, n).resolve() for n in ("kernel", "kernel_out", "stock", "output"))
    if out.exists() or any(c in str(out) for c in " ()"):
        raise SystemExit("Use a new output path without spaces or parentheses")
    exports = subprocess.check_output(["modprobe", "--show-exports", str(stock)], text=True)
    target = next(line.split()[0] for line in exports.splitlines()
                  if len(line.split()) == 2 and line.split()[1] == "msm_cvp_open")
    plan = json.loads(PLAN.read_text())["headers"]
    trials = [("baseline", (PORT / HEADER).read_bytes(), None)]
    for item in plan:
        if not item["probe"]:
            continue
        req = urllib.request.Request(item["url"], headers={"User-Agent": "NX809J-reconstruction"})
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read()
        if sha(data) != item["sha256"]:
            raise SystemExit("Header hash mismatch: " + item["url"])
        trials.append((item["revision"], data, item["url"]))
    out.mkdir(parents=True)
    results = []
    for label, data, url in trials:
        dest = out / label
        shutil.copytree(PORT, dest)
        (dest / HEADER).write_bytes(data)
        cmd = ["make", "-j8", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
               "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1", "M=" + str(dest),
               "NX809J_ROOT=" + str(ROOT), "msm/eva/msm_cvp_core.o"]
        with (dest / "build.log").open("w") as log:
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
        cmdtext = (dest / "msm/eva/.msm_cvp_core.o.cmd").read_text()
        crc = re.search(r"^#SYMVER msm_cvp_open (0x[0-9a-f]+)$", cmdtext, re.M)
        if not crc:
            raise SystemExit("Missing generated CRC")
        results.append({"revision": label, "url": url, "header_sha256": sha(data),
                        "crc": crc[1], "matches_stock": crc[1].lower() == target.lower()})
    report = {"stock_sha256": sha(stock.read_bytes()), "stock_crc": target,
              "trials": results, "scope": "Isolated core object CRC probes only. No device test."}
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
