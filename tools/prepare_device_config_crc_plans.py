#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Derive CRC plans for the reviewed device configuration without changing expected CRCs."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-msm-eva-source-abi"
CONFIG_SHA256 = "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"
BASE_CONFIG_SHA256 = "a759957a4ecdd3da321549a8f60832266cdacd3a64bf64c914d2b49aa5f8d74a"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--include-eva", action="store_true", help="Also derive the larger EVA kernel plan")
    a = p.parse_args()
    if sha(a.config.read_bytes()) != CONFIG_SHA256:
        raise SystemExit("Configuration differs from the reviewed device configuration")
    if a.output.exists():
        raise SystemExit("Output directory must be new")
    plans = {}
    names = ["llcc", "mmrm", "gh-msgq"] + (["msm-eva"] if a.include_eva else [])
    for name in names:
        base = "kernel-crc-plan.json" if name == "msm-eva" else name + "-kernel-crc-plan.json"
        data = (REF / base).read_bytes()
        plan = json.loads(data)
        if plan["kernel_config_sha256"] != BASE_CONFIG_SHA256:
            raise SystemExit("Base configuration changed: " + name)
        plan["kernel_config_sha256"] = CONFIG_SHA256
        plans[name] = (plan, sha(data))
    a.output.mkdir(parents=True)
    provenance = {}
    for name, (plan, base_sha) in plans.items():
        data = (json.dumps(plan, indent=2, sort_keys=True) + "\n").encode()
        (a.output / (name + "-kernel-crc-plan.json")).write_bytes(data)
        provenance[name] = {"base_plan_sha256": base_sha, "derived_plan_sha256": sha(data)}
    (a.output / "provenance.json").write_text(json.dumps({
        "config_sha256": CONFIG_SHA256, "change": "Only kernel_config_sha256 changed. Expected CRCs and source hashes are unchanged.",
        "plans": provenance}, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
