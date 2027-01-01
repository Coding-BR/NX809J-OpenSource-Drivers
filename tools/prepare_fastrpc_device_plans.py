#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Derive FastRPC CRC plans for the reviewed device configuration."""
import argparse
import hashlib
import json
from pathlib import Path

from prepare_device_config_crc_plans import CONFIG_SHA256, BASE_CONFIG_SHA256

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-fastrpc-source-review"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    if sha(a.config.read_bytes()) != CONFIG_SHA256 or a.output.exists():
        raise SystemExit("Expected the reviewed configuration and a new output directory")
    plans = {}
    for name in ("kernel-crc-plan.json", "mem-buf-kernel-crc-plan.json",
                 "gh-rm-kernel-crc-plan.json", "mem-prot-kernel-crc-plan.json",
                 "scm-kernel-crc-plan.json"):
        data = (REF / name).read_bytes()
        plan = json.loads(data)
        if plan["kernel_config_sha256"] != BASE_CONFIG_SHA256:
            raise SystemExit("Unexpected base plan: " + name)
        plan["kernel_config_sha256"] = CONFIG_SHA256
        plans[name] = ((json.dumps(plan, indent=2, sort_keys=True) + "\n").encode(), sha(data))
    a.output.mkdir(parents=True)
    provenance = {}
    for name, (data, base_sha) in plans.items():
        (a.output / name).write_bytes(data)
        provenance[name] = {"base_sha256": base_sha, "derived_sha256": sha(data)}
    (a.output / "provenance.json").write_text(json.dumps({
        "config_sha256": CONFIG_SHA256, "change": "Only kernel_config_sha256 changed.",
        "plans": provenance}, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
