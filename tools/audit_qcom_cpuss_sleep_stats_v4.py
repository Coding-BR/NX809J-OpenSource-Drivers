#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the scoped offline runtime match for CPUSS sleep statistics."""
import argparse
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from audit_offline_candidate import exports, run, versions
from compare_ledtrig_functions import inspect as functions
from compare_module_runtime import compare_contents, inspect as relocations

EXPORT_SECTIONS = ("__ksymtab", "__ksymtab_gpl", "__kcrctab", "__kcrctab_gpl", "__ksymtab_strings")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export_sections(path):
    result = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        for name in EXPORT_SECTIONS:
            sec = elf.get_section_by_name(name)
            rel = elf.get_section_by_name(".rela" + name)
            entries = []
            if rel:
                symbols = elf.get_section(rel["sh_link"])
                for item in rel.iter_relocations():
                    sym = symbols.get_symbol(item["r_info_sym"])
                    idx = sym["st_shndx"]
                    target = sym.name or (elf.get_section(idx).name if isinstance(idx, int) else str(idx))
                    entries.append((item["r_offset"], item["r_info_type"], target,
                                    sym["st_value"], item["r_addend"]))
            result[name] = (sec.data() if sec else None, sorted(entries))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--provider", type=Path, required=True)
    a = p.parse_args()
    sv, cv = versions(a.stock), versions(a.candidate)
    sf, cf = functions(a.stock), functions(a.candidate)
    sr, cr = relocations(a.stock), relocations(a.candidate)
    contents = compare_contents(a.stock, a.candidate)
    se, ce = export_sections(a.stock), export_sections(a.candidate)
    sx, cx = exports(a.stock), exports(a.candidate)
    sm = run("modinfo", "-F", "vermagic", str(a.stock))
    cm = run("modinfo", "-F", "vermagic", str(a.candidate))
    metadata = {k: run("modinfo", "-F", k, str(a.stock)) == run("modinfo", "-F", k, str(a.candidate))
                for k in ("alias", "license", "depends")}
    provider_exports = dict(row.split()[::-1] for row in exports(a.provider))
    provider_crc = provider_exports.get("get_telemetry_counter_value")
    checks = dict(telemetry_provider=(a.provider.stem == "cpuss_telemetry"
                                      and provider_crc is not None
                                      and sv.get("get_telemetry_counter_value") == provider_crc),
                  import_versions=sv == cv, export_versions=sx == cx,
                  functions=sf == cf, runtime_contents=all(contents.values()),
                  runtime_relocations=sr == cr,
                  export_sections=all(se[n] == ce[n] for n in EXPORT_SECTIONS),
                  vermagic_suffix=sm.partition(" ")[2] == cm.partition(" ")[2],
                  metadata=all(metadata.values()))
    passed = all(checks.values())
    report = dict(status="OFFLINE_RUNTIME_MATCH" if passed else "REVIEW_REQUIRED",
                  strict_runtime_match=passed,
                  source_url="https://github.com/OnePlusOSS/android_kernel_oneplus_sm8850/blob/d56830f69fa7cdda22716d65c8a7c89848938cf2/drivers/soc/qcom/qcom_cpuss_sleep_stats_v4.c",
                  stock_sha256=sha(a.stock), candidate_sha256=sha(a.candidate),
                  provider_sha256=sha(a.provider), telemetry_provider_crc=provider_crc,
                  stock_functions=len(sf), candidate_functions=len(cf),
                  matching_function_bytes=sum(sf[n]["raw_sha256"] == cf[n]["raw_sha256"] for n in sf.keys() & cf.keys()),
                  stock_imports=len(sv), candidate_imports=len(cv),
                  stock_exports=len(sx), candidate_exports=len(cx),
                  stock_vermagic=sm, candidate_vermagic=cm, checks=checks,
                  content_sections=contents, metadata=metadata,
                  device_access=False, signed=False, kernel_acceptance_tested=False, hardware_tested=False)
    print(json.dumps(report, indent=2, sort_keys=True))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
