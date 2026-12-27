#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare a CoreSight candidate with its local original and provider."""
import argparse
import hashlib
import json
from pathlib import Path

from audit_offline_candidate import exports, run, versions
from compare_ledtrig_functions import inspect as functions
from compare_module_runtime import compare_contents, inspect as relocations

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--module", choices=("coresight-replicator", "coresight-funnel"), required=True)
for arg in ("stock", "candidate", "provider"):
    p.add_argument("--" + arg, type=Path, required=True)
a = p.parse_args()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


sv, cv = versions(a.stock), versions(a.candidate)
sf, cf = functions(a.stock), functions(a.candidate)
sr, cr = relocations(a.stock), relocations(a.candidate)
contents = compare_contents(a.stock, a.candidate)
provider = {name: crc for crc, name in (row.split() for row in exports(a.provider))}
used = {name: provider[name] for name in sv.keys() & provider.keys()}
sm = run("modinfo", "-F", "vermagic", str(a.stock))
cm = run("modinfo", "-F", "vermagic", str(a.candidate))
metadata = {k: run("modinfo", "-F", k, str(a.stock)) == run("modinfo", "-F", k, str(a.candidate))
            for k in ("alias", "license", "depends")}
checks = dict(import_versions=sv == cv, export_versions=exports(a.stock) == exports(a.candidate),
              functions=sf == cf, runtime_contents=all(contents.values()), runtime_relocations=sr == cr,
              provider=(a.provider.stem == "coresight" and bool(used)
                        and all(sv[name] == crc for name, crc in used.items())),
              metadata=all(metadata.values()), vermagic_suffix=sm.partition(" ")[2] == cm.partition(" ")[2])
passed = all(checks.values())
report = dict(status="OFFLINE_RUNTIME_MATCH" if passed else "REVIEW_REQUIRED",
              strict_runtime_match=passed, source_url=(
                  "https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/"
                  "d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/hwtracing/coresight/"
                  + a.module + ".c"),
              stock_sha256=sha(a.stock), candidate_sha256=sha(a.candidate), provider_sha256=sha(a.provider),
              stock_functions=len(sf), candidate_functions=len(cf),
              matching_function_bytes=sum(sf[n]["raw_sha256"] == cf[n]["raw_sha256"]
                                          for n in sf.keys() & cf.keys()),
              stock_imports=len(sv), candidate_imports=len(cv), provider_symbols=used,
              stock_vermagic=sm, candidate_vermagic=cm, checks=checks, content_sections=contents,
              device_access=False, signed=False, kernel_acceptance_tested=False, hardware_tested=False)
print(json.dumps(report, indent=2, sort_keys=True))
if not passed:
    raise SystemExit(1)
