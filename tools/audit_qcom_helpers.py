#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Audit QCOM helper candidates against original modules."""
import argparse
import hashlib
import json
from pathlib import Path
from audit_offline_candidate import exports, run, versions
from audit_platform_mpam import export_sections, EXPORT_SECTIONS
from compare_ledtrig_functions import inspect as functions
from compare_module_runtime import compare_codetag_lines, compare_contents, inspect as relocations

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "references/nx809j-offline-qcom-helpers/sources.json").read_text())
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--module", choices=manifest["modules"], required=True)
p.add_argument("--stock", type=Path, required=True)
p.add_argument("--candidate", type=Path, required=True)
p.add_argument("--provider", type=Path, action="append", default=[])
a = p.parse_args()
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

sv, cv = versions(a.stock), versions(a.candidate)
sf, cf = functions(a.stock), functions(a.candidate)
contents = compare_contents(a.stock, a.candidate)
tags = compare_codetag_lines(a.stock, a.candidate)
se, ce = export_sections(a.stock), export_sections(a.candidate)
deps = set(filter(None, run("modinfo", "-F", "depends", str(a.stock)).split(",")))
providers = {}
for path in a.provider:
    exp = {name: crc for crc, name in (row.split() for row in exports(path))}
    used = {n: exp[n] for n in sv.keys() & exp.keys()}
    if not used or any(sv[n] != crc for n, crc in used.items()):
        raise SystemExit("Provider CRC mismatch: " + str(path))
    providers[path.stem] = dict(sha256=sha(path), symbols=used)
inferred = {}
if a.module in ("dcc_v2", "qcom_va_minidump"):
    inferred = {"minidump": [n for n in ("msm_minidump_add_region", "msm_minidump_enabled") if n in sv]}
sm, cm = (run("modinfo", "-F", "vermagic", str(path)) for path in (a.stock, a.candidate))
metadata = {k: run("modinfo", "-F", k, str(a.stock)) == run("modinfo", "-F", k, str(a.candidate))
            for k in ("alias", "license")}
metadata["depends"] = (set(run("modinfo", "-F", "depends", str(a.candidate)).split(",")) ==
                       set(run("modinfo", "-F", "depends", str(a.stock)).split(",")))
checks = dict(providers=deps == providers.keys() | inferred.keys() and
              all(n in sv for names in inferred.values() for n in names),
              imports=sv == cv, exports=exports(a.stock) == exports(a.candidate),
              functions=sf == cf, contents=all(v for k, v in contents.items() if k != ".codetag.alloc_tags"),
              allocation_tags=tags["match"], relocations=relocations(a.stock) == relocations(a.candidate),
              export_sections=all(se[n] == ce[n] for n in EXPORT_SECTIONS),
              metadata=all(metadata.values()), vermagic_suffix=sm.partition(" ")[2] == cm.partition(" ")[2])
passed = all(checks.values())
report = dict(status=("OFFLINE_MATCH_ABI_REVIEW" if inferred else "OFFLINE_RUNTIME_MATCH") if passed else "REVIEW_REQUIRED",
              source_url=manifest["modules"][a.module]["url"], stock_sha256=sha(a.stock),
              candidate_sha256=sha(a.candidate), providers=providers, inferred_providers=inferred,
              stock_functions=len(sf), candidate_functions=len(cf), stock_imports=len(sv), candidate_imports=len(cv),
              stock_exports=len(exports(a.stock)), checks=checks, content_sections=contents,
              allocation_tags=tags, metadata=metadata, stock_vermagic=sm, candidate_vermagic=cm,
              device_access=False, signed=False, kernel_acceptance_tested=False, hardware_tested=False)
print(json.dumps(report, indent=2, sort_keys=True))
if not passed:
    raise SystemExit(1)
