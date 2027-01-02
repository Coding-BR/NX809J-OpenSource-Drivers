#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build pinned public EVA core revisions in isolated directories for ABI review."""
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
MANIFEST = ROOT / "references/nx809j-msm-eva-source-abi/eva-core-revisions-20270102.json"
CONFIG_SHA = "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"
STOCK_SHA = "fecb8e1419900adad5e6a1320113e595d19a4c89eda5e52926d1e608fa463f6e"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "stock", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--manifest", type=Path, default=MANIFEST)
    p.add_argument("--source-dir", type=Path, help="Optional directory of pinned revision folders")
    a = p.parse_args()
    out = a.output.resolve()
    if out.exists() or any(c in str(out) for c in " ()"):
        p.error("Use a new output path without spaces or parentheses")
    if sha((a.kernel_out / ".config").read_bytes()) != CONFIG_SHA:
        p.error("Unexpected device configuration")
    if sha(a.stock.read_bytes()) != STOCK_SHA:
        p.error("Unexpected stock module")
    exports = subprocess.check_output(["modprobe", "--show-exports", str(a.stock)], text=True)
    target = next(line.split()[0] for line in exports.splitlines() if line.split()[1] == "msm_cvp_open")
    revisions = json.loads(a.manifest.read_text())
    out.mkdir(parents=True)
    results = []
    for item in revisions:
        dest = out / item["revision"]
        shutil.copytree(PORT, dest)
        for key, filename in (("core_c", "msm_cvp_core.c"), ("core_h", "msm_cvp_core.h"),
                              ("internal_h", "msm_cvp_internal.h")):
            spec = item[key]
            if a.source_dir:
                data = (a.source_dir / item["revision"] / filename).read_bytes()
            else:
                request = urllib.request.Request(spec["url"], headers={"User-Agent": "NX809J-reconstruction"})
                with urllib.request.urlopen(request, timeout=30) as response:
                    data = response.read()
            if sha(data) != spec["sha256"]:
                raise SystemExit("Source hash mismatch: " + key)
            (dest / "msm/eva" / filename).write_bytes(data)
        cmd = ["make", "-j8", "-C", str(a.kernel.resolve()), "O=" + str(a.kernel_out.resolve()),
               "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
               "M=" + str(dest), "NX809J_ROOT=" + str(ROOT), "msm/eva/msm_cvp_core.o"]
        with (dest / "build.log").open("w") as log:
            r = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT)
        result = {"revision": item["revision"], "build_ok": r.returncode == 0}
        if r.returncode == 0:
            cmdtext = (dest / "msm/eva/.msm_cvp_core.o.cmd").read_text()
            match = re.search(r"^#SYMVER msm_cvp_open (0x[0-9a-f]+)$", cmdtext, re.M)
            result.update(crc=match[1] if match else None,
                          matches_stock=bool(match and match[1] == target),
                          object_sha256=sha((dest / "msm/eva/msm_cvp_core.o").read_bytes()))
        results.append(result)
    report = {"stock_sha256": STOCK_SHA, "stock_crc": target, "config_sha256": CONFIG_SHA,
              "revisions": results, "device_access": False,
              "scope": "Pinned public core source and headers only. No CRC overrides or installation."}
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
