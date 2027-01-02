#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Plan source compilation of the PMU's kernel imports using pinned provider plans."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

CONFIG = "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"
STOCK = "a74113c28951f5c5a49777c23a13df0de907455534deb9415c3cdbe8370492c8"
EXTRA = {"__cpu_possible_mask": "kernel/cpu.c", "_dev_info": "drivers/base/core.c",
         "log_read_mmio": "lib/trace_readwrite.c", "log_post_read_mmio": "lib/trace_readwrite.c",
         "log_write_mmio": "lib/trace_readwrite.c", "log_post_write_mmio": "lib/trace_readwrite.c",
         "platform_get_resource_byname": "drivers/base/platform.c",
         "devm_ioremap_resource": "lib/devres.c",
         "perf_pmu_register": "kernel/events/core.c",
         "__per_cpu_offset": "mm/percpu.c"}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "config", "stock", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--base-plan", type=Path, action="append", required=True)
    a = p.parse_args()
    if sha(a.config) != CONFIG or sha(a.stock) != STOCK or a.output.exists():
        raise SystemExit("Unexpected config, stock or output")
    expected = {n: c for c, n in (l.split() for l in subprocess.check_output(
        ["modprobe", "--show-modversions", str(a.stock)], text=True).splitlines())}
    mapping = {}
    for path in a.base_plan:
        for obj in json.loads(path.read_text())["objects"]:
            if sha(a.kernel / obj["source"]) != obj["sha256"]:
                raise SystemExit("Kernel source differs: " + obj["source"])
            for name, crc in obj["symbols"].items():
                if expected.get(name) == crc:
                    mapping[name] = (obj["source"], obj["target"])
    for name, source in EXTRA.items():
        if name in expected and name not in mapping:
            mapping[name] = (source, str(Path(source).with_suffix(".o")))
    if set(mapping) != set(expected):
        raise SystemExit("Unmapped symbols: " + str(sorted(set(expected) - set(mapping))))
    objects = {}
    for name, (source, target) in sorted(mapping.items()):
        obj = objects.setdefault(source, {"source": source, "target": target,
                                         "sha256": sha(a.kernel / source), "symbols": {}})
        obj["symbols"][name] = expected[name]
    result = {"stock_sha256": STOCK, "kernel_config_sha256": CONFIG,
              "objects": list(objects.values())}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
