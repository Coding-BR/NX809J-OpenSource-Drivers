#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Combine verified offline artifacts for the ramdisk reconstruction index."""
import argparse
import hashlib
import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("diagnostic", "kcfi", "emulation", "extended", "repeat", "vermagic", "source", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    diagnostic, kcfi, emulation, extended, repeat = (
        read(getattr(a, name)) for name in ("diagnostic", "kcfi", "emulation", "extended", "repeat"))
    stock, candidate = diagnostic["stock_sha256"], diagnostic["candidate_sha256"]
    vermagic = read(a.vermagic)
    if (vermagic["stock_sha256"], vermagic["candidate_sha256"]) != (stock, candidate):
        raise ValueError("Vermagic evidence artifact mismatch")
    for report in (kcfi, emulation, extended):
        if (report["stock_sha256"], report["candidate_sha256"]) != (stock, candidate):
            raise ValueError("Evidence artifact mismatch")
    if repeat["stock_sha256"] != candidate:
        raise ValueError("Repeat comparison does not reference the candidate")
    if emulation["mismatches"] or extended["mismatches"]:
        raise ValueError("Emulation contains mismatches")
    result = dict(diagnostic)
    result.update({
        "source_sha256": hashlib.sha256(a.source.read_bytes()).hexdigest(),
        "matching_export_count": len(diagnostic["candidate_exports"]) if diagnostic["export_versions_match"] else 0,
        "provider_counts": {"source_built_kernel": diagnostic["source_built_imports"]},
        "vermagic_reproduced_by_kbuild": vermagic["vermagic_match"],
        "executable_sections_unchanged_by_release": vermagic["executable_sections_match_previous"],
        "kcfi_shared_count": kcfi["shared_tag_count"],
        "kcfi_matching_count": kcfi["shared_tag_count"] - len(kcfi["differences"]),
        "kcfi_differences": kcfi["differences"],
        "emulation_cases": sum(emulation["cases"].values()),
        "extended_emulation_cases": sum(extended["cases"].values()),
        "repeat_candidate_sha256": repeat["candidate_sha256"],
        "repeat_normalized_runtime_match": repeat["match"],
        "repeat_byte_identical": candidate == repeat["candidate_sha256"],
    })
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
