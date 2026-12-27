#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Audit the offline GLINK SMEM reconstruction and available provider."""
import argparse
import hashlib
import json
from pathlib import Path
from audit_offline_candidate import exports, run, versions
from audit_platform_mpam import export_sections, EXPORT_SECTIONS
from compare_ledtrig_functions import inspect as functions
from compare_module_runtime import compare_codetag_lines, compare_contents, inspect as relocations

p = argparse.ArgumentParser(description=__doc__)
for arg in ("stock", "candidate", "provider"):
    p.add_argument("--" + arg, type=Path, required=True)
a = p.parse_args()
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

sv, cv = versions(a.stock), versions(a.candidate)
sf, cf = functions(a.stock), functions(a.candidate)
contents = compare_contents(a.stock, a.candidate)
tags = compare_codetag_lines(a.stock, a.candidate)
se, ce = export_sections(a.stock), export_sections(a.candidate)
provider = {name: crc for crc, name in (row.split() for row in exports(a.provider))}
used = {n: provider[n] for n in sv.keys() & provider.keys()}
sm, cm = (run("modinfo", "-F", "vermagic", str(path)) for path in (a.stock, a.candidate))
metadata = {k: run("modinfo", "-F", k, str(a.stock)) == run("modinfo", "-F", k, str(a.candidate))
            for k in ("alias", "license")}
metadata["depends"] = (set(run("modinfo", "-F", "depends", str(a.stock)).split(",")) ==
                       set(run("modinfo", "-F", "depends", str(a.candidate)).split(",")))
checks = dict(provider=a.provider.stem == "qcom_glink" and len(used) == 5 and all(sv[n] == crc for n, crc in used.items()),
              import_versions=sv == cv, export_versions=exports(a.stock) == exports(a.candidate),
              functions=sf == cf, runtime_contents=all(v for k, v in contents.items() if k != ".codetag.alloc_tags"),
              allocation_tags=tags["match"], runtime_relocations=relocations(a.stock) == relocations(a.candidate),
              export_sections=all(se[n] == ce[n] for n in EXPORT_SECTIONS),
              metadata=all(metadata.values()), vermagic_suffix=sm.partition(" ")[2] == cm.partition(" ")[2])
passed = all(checks.values())
report = dict(status="OFFLINE_MATCH_ABI_REVIEW" if passed else "REVIEW_REQUIRED",
              source_url="https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/rpmsg/qcom_glink_smem.c",
              stock_sha256=sha(a.stock), candidate_sha256=sha(a.candidate), provider_sha256=sha(a.provider),
              provider_symbols=used, stock_functions=len(sf), candidate_functions=len(cf),
              matching_function_bytes=sum(sf[n]["raw_sha256"] == cf[n]["raw_sha256"] for n in sf.keys() & cf.keys()),
              stock_imports=len(sv), candidate_imports=len(cv), stock_exports=len(exports(a.stock)),
              stock_vermagic=sm, candidate_vermagic=cm, checks=checks, content_sections=contents,
              allocation_tags=tags, metadata=metadata,
              provider_ownership="qcom_glink verified from stock exports; smem and qcom_ipc_logging inferred from stock metadata and API names",
              device_access=False, signed=False, kernel_acceptance_tested=False, hardware_tested=False)
print(json.dumps(report, indent=2, sort_keys=True))
if not passed:
    raise SystemExit(1)
