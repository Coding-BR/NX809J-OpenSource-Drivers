#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Audit fingerprint build metadata and optionally read the device kernel release."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from elftools.elf.elffile import ELFFile


def output(*args):
    return subprocess.check_output([str(a) for a in args], text=True).strip()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def executable_sections(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        return {s.name: hashlib.sha256(s.data()).hexdigest() for s in elf.iter_sections()
                if s["sh_flags"] & 4 and s["sh_size"]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("stock", "candidate", "kernel-source", "kernel-out"):
        p.add_argument("--" + arg, type=Path, required=True)
    p.add_argument("--previous", type=Path, help="Candidate before the release change")
    p.add_argument("--adb", type=Path, help="Optional adb executable for read-only uname")
    a = p.parse_args()
    version_source = a.kernel_source / "kernel/module/version.c"
    stock = output("modinfo", "-F", "vermagic", a.stock)
    candidate = output("modinfo", "-F", "vermagic", a.candidate)
    stock_versions = sorted(output("modprobe", "--show-modversions", a.stock).splitlines())
    candidate_versions = sorted(output("modprobe", "--show-modversions", a.candidate).splitlines())
    config = (a.kernel_out / ".config").read_text().splitlines()
    report = {
        "stock_sha256": sha(a.stock), "candidate_sha256": sha(a.candidate),
        "stock_vermagic": stock, "candidate_vermagic": candidate,
        "vermagic_match": stock == candidate, "import_versions_match": stock_versions == candidate_versions,
        "import_count": len(candidate_versions), "config_modversions": "CONFIG_MODVERSIONS=y" in config,
        "kbuild_release": (a.kernel_out / "include/config/kernel.release").read_text().strip(),
        "historical_version_source_sha256": sha(version_source),
        "historical_source_note": "same_magic skips the release prefix when has_crcs is true. Identity with the running kernel source is unproven.",
        "device_writes": False, "hardware_tested": False,
    }
    if a.previous:
        report["previous_candidate_sha256"] = sha(a.previous)
        report["previous_vermagic"] = output("modinfo", "-F", "vermagic", a.previous)
        report["executable_sections_match_previous"] = executable_sections(a.previous) == executable_sections(a.candidate)
    if a.adb:
        report["running_kernel_release"] = output(a.adb, "shell", "uname", "-r").replace("\r", "")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
