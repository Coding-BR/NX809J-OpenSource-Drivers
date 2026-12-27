#!/usr/bin/env python3
"""Audit the provisional qcom_edac candidate without loading it."""
import argparse
import hashlib
import json
from pathlib import Path

from audit_offline_candidate import build_id, exports, run, sha, verify_signature, versions
from compare_ledtrig_functions import inspect


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("stock", "candidate", "certificate", "runtime-result", "emulation-result"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    payload = verify_signature(a.candidate, a.certificate)
    stock_sha = sha(a.stock.read_bytes())
    candidate_sha = sha(a.candidate.read_bytes())
    runtime = json.loads(a.runtime_result.read_text())
    emu = json.loads(a.emulation_result.read_text())
    stock, candidate = inspect(a.stock), inspect(a.candidate)
    changed = sorted(k for k in stock.keys() | candidate.keys()
                     if k not in stock or k not in candidate or
                     stock[k]["raw_sha256"] != candidate[k]["raw_sha256"])
    old, new = versions(a.stock), versions(a.candidate)
    magic_old = run("modinfo", "-F", "vermagic", str(a.stock))
    magic_new = run("modinfo", "-F", "vermagic", str(a.candidate))
    sections = sorted(k for k, v in runtime["content_sections"].items() if not v)
    relocs = sorted(k for k, v in runtime["sections"].items() if not v["match"])
    text = runtime["sections"][".rela.text"]
    relocated_in_handler = all(row[0].startswith("llcc_ecc_irq_handler+")
                               for row in text["stock_only"] + text["candidate_only"])
    passed = (changed == ["llcc_ecc_irq_handler"] and len(stock) == len(candidate) == 7
              and old == new and len(old) == 17 and exports(a.stock) == exports(a.candidate) == []
              and magic_old.partition(" ")[2] == magic_new.partition(" ")[2]
              and sections == [".text"] and relocs == [".rela.text"]
              and relocated_in_handler and runtime["named_data"]["match"]
              and runtime["named_rodata"]["match"] and runtime["allocation_tags"]["match"]
              and runtime["stock_sha256"] == emu["stock_sha256"] == stock_sha
              and runtime["candidate_sha256"] == emu["candidate_sha256"] == candidate_sha
              and emu["match"] and all(v["match"] for v in emu["cases"].values())
              and len(emu["cases"]) == 6)
    result = {
        "status": "OFFLINE_MATCH_ABI_REVIEW" if passed else "REVIEW_REQUIRED",
        "stock_sha256": stock_sha, "candidate_signed_sha256": candidate_sha,
        "candidate_payload_sha256": sha(payload), "certificate_sha256": sha(a.certificate.read_bytes()),
        "candidate_build_id": build_id(a.candidate),
        "candidate_version": run("modinfo", "-F", "version", str(a.candidate)),
        "stock_vermagic": magic_old, "candidate_vermagic": magic_new,
        "versions_match": old == new, "version_entries": len(old), "export_entries": 0,
        "matching_function_bytes": len(stock) - len(changed), "stock_functions": len(stock),
        "candidate_functions": len(candidate), "changed_functions": changed,
        "different_sections": sections, "different_relocation_sections": relocs,
        "irq_emulation_cases": len(emu["cases"]), "irq_emulation_passed": emu["match"],
        "cms_verified": True, "provider_layout_verified": False,
        "device_writes": False, "kernel_acceptance_tested": False, "hardware_tested": False,
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
