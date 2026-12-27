#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Audit the scoped SMP2P reconstruction, including allocation-tag normalization."""
import argparse
import hashlib
import json
from pathlib import Path
from audit_offline_candidate import exports, run, versions
from compare_ledtrig_functions import inspect as functions
from compare_module_runtime import compare_codetag_lines, compare_contents, inspect as relocations

p = argparse.ArgumentParser(description=__doc__)
for arg in ("stock", "candidate"):
    p.add_argument("--" + arg, type=Path, required=True)
a = p.parse_args()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


sv, cv = versions(a.stock), versions(a.candidate)
sf, cf = functions(a.stock), functions(a.candidate)
contents = compare_contents(a.stock, a.candidate)
tags = compare_codetag_lines(a.stock, a.candidate)
sr, cr = relocations(a.stock), relocations(a.candidate)
sm = run("modinfo", "-F", "vermagic", str(a.stock))
cm = run("modinfo", "-F", "vermagic", str(a.candidate))
metadata = {k: run("modinfo", "-F", k, str(a.stock)) == run("modinfo", "-F", k, str(a.candidate))
            for k in ("alias", "license")}
metadata["depends"] = (set(run("modinfo", "-F", "depends", str(a.stock)).split(",")) ==
                       set(run("modinfo", "-F", "depends", str(a.candidate)).split(",")))
checks = dict(import_versions=sv == cv, exports=exports(a.stock) == exports(a.candidate),
              functions=sf == cf, runtime_relocations=sr == cr,
              runtime_contents=all(match for name, match in contents.items() if name != ".codetag.alloc_tags"),
              allocation_tags=tags["match"], metadata=all(metadata.values()),
              vermagic_suffix=sm.partition(" ")[2] == cm.partition(" ")[2])
passed = all(checks.values())
report = dict(status="OFFLINE_MATCH_ABI_REVIEW" if passed else "REVIEW_REQUIRED",
              source_url=("https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/"
                          "d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/smp2p.c"),
              stock_sha256=sha(a.stock), candidate_sha256=sha(a.candidate),
              stock_functions=len(sf), candidate_functions=len(cf), stock_imports=len(sv),
              checks=checks, content_sections=contents, allocation_tags=tags,
              stock_vermagic=sm, candidate_vermagic=cm,
              provider_ownership="Inferred from stock dependency metadata and API names; provider binaries unavailable",
              device_access=False, signed=False, kernel_acceptance_tested=False, hardware_tested=False)
print(json.dumps(report, indent=2, sort_keys=True))
if not passed:
    raise SystemExit(1)
