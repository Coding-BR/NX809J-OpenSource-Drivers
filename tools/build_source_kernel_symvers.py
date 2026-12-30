#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Generate a restricted kernel export table using Kbuild's modpost.

Every entry must come from a hash-checked source object and match the stock
import CRC. Export kind and namespace are read by modpost from the object.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("kernel", "build", "report", "extra", "stock", "output"):
        p.add_argument("--" + arg, required=True, type=Path)
    a = p.parse_args()
    kernel, build = a.kernel.resolve(), a.build.resolve()
    expected = {n: c.lower() for c, n in (l.split() for l in subprocess.check_output(
        ["modprobe", "--show-modversions", str(a.stock)], text=True).splitlines())}
    report = json.loads(a.report.read_text())
    groups = {}
    for name, row in report["symbols"].items():
        if row["status"] != "match":
            continue
        providers = [x for x in row["providers"] if x["crc"] == expected.get(name)]
        if not providers:
            raise SystemExit("Missing matching provider: " + name)
        x = sorted(providers, key=lambda v: v["target"])[0]
        group = groups.setdefault(x["target"], {"source": x["source"], "sha256": x["sha256"], "symbols": []})
        group["symbols"].append(name)
    for x in json.loads(a.extra.read_text()):
        group = groups.setdefault(x["target"], {"source": x["source"], "sha256": x["sha256"], "symbols": []})
        group["symbols"].extend(x["symbols"])
    result = {}
    with tempfile.TemporaryDirectory(prefix="nx809j-modpost-") as temp:
        t = Path(temp)
        for target, item in sorted(groups.items()):
            src, obj = kernel / item["source"], build / target
            if hashlib.sha256(src.read_bytes()).hexdigest() != item["sha256"] or not obj.is_file():
                raise SystemExit("Source or object mismatch: " + target)
            link = t / "vmlinux.o"
            if link.is_symlink():
                link.unlink()
            link.symlink_to(obj)
            (t / ".vmlinux.objs").write_text(str(obj) + "\n")
            subprocess.run([str(build / "scripts/mod/modpost"), "-M", "-m", "-o", "Module.symvers", "vmlinux.o"],
                           cwd=t, check=True, stdout=subprocess.DEVNULL)
            exports = {}
            for line in (t / "Module.symvers").read_text().splitlines():
                crc, name, owner, kind, namespace = line.split("\t")
                exports[name] = (crc.lower(), name, owner, kind, namespace)
            for name in item["symbols"]:
                row = exports.get(name)
                if row is None or row[0] != expected.get(name):
                    raise SystemExit("Export CRC mismatch: " + name + " in " + target)
                result[name] = row
    a.output.write_text("".join("\t".join(result[n]) + "\n" for n in sorted(result)))
    print("Source-generated kernel exports:", len(result))


if __name__ == "__main__":
    main()
