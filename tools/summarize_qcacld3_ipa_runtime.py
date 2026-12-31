#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize IPA comparison output without including full relocation lists."""
import argparse
import json
from pathlib import Path


def summarize(direct, runtime):
    if any(direct[k] != runtime[k] for k in ("stock_sha256", "candidate_sha256")):
        raise ValueError("Comparisons refer to different modules")
    sections = {}
    for name, row in runtime["sections"].items():
        sections[name] = dict(match=row["match"], stock_count=row["stock_count"],
                              candidate_count=row["candidate_count"],
                              stock_only=len(row["stock_only"]),
                              candidate_only=len(row["candidate_only"]))
    return dict(
        stock_sha256=direct["stock_sha256"], candidate_sha256=direct["candidate_sha256"],
        direct=dict(scope=direct["scope"],
                    matching_function_names=direct["matching_function_names_with_references"],
                    differing_or_unresolved_names=direct["nonmatching_or_unresolved_names"],
                    stock_coverage=direct["stock_coverage"],
                    candidate_coverage=direct["candidate_coverage"]),
        runtime=dict(object_normalized_match=runtime["object_normalized_match"],
                     content_sections=runtime["content_sections"], sections=sections,
                     named_rodata=runtime["named_rodata"], named_bss=runtime["named_bss"],
                     allocation_tags_match=runtime["allocation_tags"]["match"],
                     allocation_tag_line_differences=len(runtime["allocation_tags"].get("line_differences", []))),
        limitations="Anonymous offsets and section ordering can cause differences. "
                    "The data object comparison requires a symbol map and was not enabled. "
                    "This does not establish transitive data or hardware equivalence.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--direct", type=Path, required=True)
    p.add_argument("--runtime", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    result = summarize(json.loads(a.direct.read_text()), json.loads(a.runtime.read_text()))
    with a.output.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
