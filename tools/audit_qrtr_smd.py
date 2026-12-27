#!/usr/bin/env python3
"""Audit the locally signed QRTR candidate and its separate provider probe."""
import argparse
import json
from pathlib import Path
from audit_offline_candidate import build_id, exports, run, sha, verify_signature, versions
from compare_ledtrig_functions import inspect


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("stock", "candidate", "certificate", "runtime-result", "abi-result"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    payload = verify_signature(a.candidate, a.certificate)
    old_sha, new_sha = sha(a.stock.read_bytes()), sha(a.candidate.read_bytes())
    runtime, abi = json.loads(a.runtime_result.read_text()), json.loads(a.abi_result.read_text())
    sf, cf = inspect(a.stock), inspect(a.candidate)
    same = sorted(k for k in sf.keys() & cf.keys() if sf[k]["raw_sha256"] == cf[k]["raw_sha256"])
    old, new = versions(a.stock), versions(a.candidate)
    magic_old = run("modinfo", "-F", "vermagic", str(a.stock))
    magic_new = run("modinfo", "-F", "vermagic", str(a.candidate))
    passed = (old == new and len(old) == 23 and exports(a.stock) == exports(a.candidate) == []
              and magic_old.partition(" ")[2] == magic_new.partition(" ")[2]
              and len(same) == len(sf) == len(cf) == 6 and runtime["object_normalized_match"]
              and runtime["stock_sha256"] == abi["stock_sha256"] == old_sha
              and runtime["candidate_sha256"] == new_sha
              and abi["matching"] == 2 and len(abi["symbols"]) == 5)
    print(json.dumps({"status": "OFFLINE_MATCH_ABI_REVIEW" if passed else "REVIEW_REQUIRED",
                      "stock_sha256": old_sha, "candidate_signed_sha256": new_sha,
                      "candidate_payload_sha256": sha(payload),
                      "certificate_sha256": sha(a.certificate.read_bytes()),
                      "candidate_build_id": build_id(a.candidate),
                      "candidate_version": run("modinfo", "-F", "version", str(a.candidate)),
                      "stock_vermagic": magic_old, "candidate_vermagic": magic_new,
                      "versions_match": old == new, "version_entries": len(old),
                      "export_entries": 0, "matching_function_bytes": len(same),
                      "stock_functions": len(sf), "candidate_functions": len(cf),
                      "runtime_sections_match": runtime["object_normalized_match"],
                      "provider_probe_matching": abi["matching"],
                      "provider_probe_total": len(abi["symbols"]),
                      "cms_verified": True, "device_writes": False,
                      "kernel_acceptance_tested": False, "hardware_tested": False},
                     indent=2, sort_keys=True))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
