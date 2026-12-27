#!/usr/bin/env python3
"""Audit a signed sleep-state candidate and its scoped offline evidence."""
import argparse
import json
from pathlib import Path
from audit_offline_candidate import build_id, exports, run, sha, verify_signature, versions
from compare_ledtrig_functions import inspect


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("stock", "candidate", "certificate", "runtime-result", "emulation-result", "abi-result"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    payload = verify_signature(a.candidate, a.certificate)
    old_sha, new_sha = sha(a.stock.read_bytes()), sha(a.candidate.read_bytes())
    runtime, emu, abi = (json.loads(x.read_text()) for x in
                         (a.runtime_result, a.emulation_result, a.abi_result))
    sf, cf = inspect(a.stock), inspect(a.candidate)
    same = sorted(k for k in sf.keys() & cf.keys() if sf[k]["raw_sha256"] == cf[k]["raw_sha256"])
    old, new = versions(a.stock), versions(a.candidate)
    magic_old, magic_new = (run("modinfo", "-F", "vermagic", str(f)) for f in (a.stock, a.candidate))
    passed = (old == new and len(old) == 16 and exports(a.stock) == exports(a.candidate) == []
              and magic_old.partition(" ")[2] == magic_new.partition(" ")[2]
              and len(same) == len(sf) == len(cf) == 4 and runtime["object_normalized_match"]
              and runtime["stock_sha256"] == emu["stock_sha256"] == abi["stock_sha256"] == old_sha
              and runtime["candidate_sha256"] == emu["candidate_sha256"] == new_sha
              and emu["match"] and len(emu["cases"]) == 8 and abi["matching"] == 4
              and "provider_symvers_sha256" in abi
              and len(abi["symbols"]) == 4)
    print(json.dumps({"status": "OFFLINE_MATCH_ABI_REVIEW" if passed else "REVIEW_REQUIRED",
                      "stock_sha256": old_sha, "candidate_signed_sha256": new_sha,
                      "candidate_payload_sha256": sha(payload),
                      "certificate_sha256": sha(a.certificate.read_bytes()),
                      "candidate_build_id": build_id(a.candidate),
                      "candidate_version": run("modinfo", "-F", "version", str(a.candidate)),
                      "stock_vermagic": magic_old, "candidate_vermagic": magic_new,
                      "versions_match": old == new, "version_entries": len(old), "export_entries": 0,
                      "matching_function_bytes": len(same), "stock_functions": len(sf),
                      "candidate_functions": len(cf), "runtime_sections_match": runtime["object_normalized_match"],
                      "notifier_emulation_cases": len(emu["cases"]), "notifier_emulation_passed": emu["match"],
                      "provider_probe_matching": abi["matching"], "provider_probe_total": len(abi["symbols"]),
                      "full_provider_source_compiled": "provider_symvers_sha256" in abi,
                      "shared_firmware_layout_verified": False, "cms_verified": True,
                      "device_writes": False, "kernel_acceptance_tested": False, "hardware_tested": False},
                     indent=2, sort_keys=True))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
