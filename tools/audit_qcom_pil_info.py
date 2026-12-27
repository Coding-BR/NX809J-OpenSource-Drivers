#!/usr/bin/env python3
"""Audit the local PIL information candidate, including its reordered string pool."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
from elftools.elf.elffile import ELFFile
from audit_offline_candidate import build_id, run, sha, verify_signature
from compare_ledtrig_functions import inspect


def string_pool(path):
    with path.open("rb") as f:
        section = ELFFile(f).get_section_by_name(".rodata.str1.1")
        if section is None:
            raise ValueError("Missing string pool")
        data = section.data()
        if not data.endswith(b"\0"):
            raise ValueError("Unterminated string pool")
        return Counter(data[:-1].split(b"\0"))


def symbols(path, option):
    output = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in output.splitlines())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("stock", "candidate", "runtime-result", "certificate"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    payload = verify_signature(a.candidate, a.certificate)
    old_sha, new_sha = (sha(f.read_bytes()) for f in (a.stock, a.candidate))
    runtime = json.loads(a.runtime_result.read_text())
    sf, cf = inspect(a.stock), inspect(a.candidate)
    same = sorted(k for k in sf.keys() & cf.keys()
                  if sf[k]["raw_sha256"] == cf[k]["raw_sha256"])
    old, new = (symbols(f, "--show-modversions") for f in (a.stock, a.candidate))
    old_exp, new_exp = (symbols(f, "--show-exports") for f in (a.stock, a.candidate))
    magic_old, magic_new = (run("modinfo", "-F", "vermagic", str(f)) for f in (a.stock, a.candidate))
    pools_match = string_pool(a.stock) == string_pool(a.candidate)
    other_content = all(v for k, v in runtime["content_sections"].items() if k != ".rodata.str1.1")
    relocations = all(x["match"] for x in runtime["sections"].values())
    passed = (runtime["stock_sha256"] == old_sha and runtime["candidate_sha256"] == new_sha
              and len(same) == len(sf) == len(cf) == 5 and old == new
              and old_exp == new_exp and set(old_exp) == {"qcom_pil_info_store", "qcom_pil_timeouts_disabled"}
              and pools_match and other_content and relocations
              and runtime["named_data"]["match"] and runtime["allocation_tags"]["match"]
              and magic_old.partition(" ")[2] == magic_new.partition(" ")[2])
    print(json.dumps({"status": "OFFLINE_RUNTIME_MATCH" if passed else "REVIEW_REQUIRED",
                      "stock_sha256": old_sha, "candidate_signed_sha256": new_sha,
                      "candidate_payload_sha256": sha(payload),
                      "certificate_sha256": sha(a.certificate.read_bytes()),
                      "candidate_build_id": build_id(a.candidate),
                      "candidate_version": run("modinfo", "-F", "version", str(a.candidate)),
                      "stock_vermagic": magic_old, "candidate_vermagic": magic_new,
                      "stock_functions": len(sf), "candidate_functions": len(cf),
                      "matching_function_bytes": len(same), "versions_match": old == new,
                      "version_entries": len(old), "exports_match": old_exp == new_exp,
                      "export_entries": len(old_exp), "string_pool_multiset_match": pools_match,
                      "other_content_sections_match": other_content,
                      "relocations_match": relocations, "cms_verified": True,
                      "device_writes": False, "kernel_acceptance_tested": False,
                      "hardware_tested": False}, indent=2, sort_keys=True))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
