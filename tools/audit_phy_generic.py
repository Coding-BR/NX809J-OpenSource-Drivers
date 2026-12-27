#!/usr/bin/env python3
"""Audit phy-generic with a separately scoped emulation for one changed function."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from audit_offline_candidate import build_id, run, sha, verify_signature, versions
from compare_ledtrig_functions import inspect

def exports(path):
    return sorted(run("modprobe", "--show-exports", str(path)).splitlines())

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "certificate", "runtime-result", "emulation-result"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    payload = verify_signature(a.candidate, a.certificate)
    stock_sha, candidate_sha = sha(a.stock.read_bytes()), sha(a.candidate.read_bytes())
    runtime = json.loads(a.runtime_result.read_text())
    emu = json.loads(a.emulation_result.read_text())
    if (runtime["stock_sha256"], runtime["candidate_sha256"]) != (stock_sha, candidate_sha):
        raise ValueError("Runtime report refers to different artifacts")
    if (emu["stock_sha256"], emu["candidate_sha256"]) != (stock_sha, candidate_sha):
        raise ValueError("Emulation report refers to different artifacts")
    old, new = versions(a.stock), versions(a.candidate)
    old_exports, new_exports = exports(a.stock), exports(a.candidate)
    sf, cf = inspect(a.stock), inspect(a.candidate)
    changed = sorted(k for k in sf.keys() | cf.keys()
                     if k not in sf or k not in cf or sf[k]["raw_sha256"] != cf[k]["raw_sha256"])
    contents = sorted(k for k, v in runtime["content_sections"].items() if not v)
    relocations = sorted(k for k, v in runtime["sections"].items() if not v["match"])
    text_diff = runtime["sections"][".rela.text"]
    rels = text_diff["stock_only"] + text_diff["candidate_only"]
    magic_old, magic_new = run("modinfo", "-F", "vermagic", str(a.stock)), run("modinfo", "-F", "vermagic", str(a.candidate))
    exact = (not changed and not contents and not relocations and sf.keys() == cf.keys()
             and runtime["object_normalized_match"])
    scoped = (changed == ["usb_phy_generic_register"] and contents == [".init.eh_frame", ".text"]
              and relocations == [".rela.text"] and all(r[0].startswith("usb_phy_generic_register+") for r in rels))
    passed = (old == new and old_exports == new_exports and bool(old)
              and magic_old.partition(" ")[2] == magic_new.partition(" ")[2]
              and emu["match"] and (exact or scoped))
    report = {
        "status": ("OFFLINE_RUNTIME_MATCH" if exact else "OFFLINE_SCOPED_MATCH") if passed else "REVIEW_REQUIRED",
        "stock_sha256": stock_sha, "candidate_signed_sha256": candidate_sha,
        "candidate_payload_sha256": sha(payload), "certificate_sha256": sha(a.certificate.read_bytes()),
        "candidate_build_id": build_id(a.candidate), "candidate_version": run("modinfo", "-F", "version", str(a.candidate)),
        "stock_vermagic": magic_old, "candidate_vermagic": magic_new,
        "versions_match": old == new, "version_entries": len(old),
        "exports_match": old_exports == new_exports, "export_entries": len(old_exports),
        "matching_function_bytes": len(sf.keys() & cf.keys()) - len([k for k in changed if k in sf and k in cf]),
        "stock_functions": len(sf), "candidate_functions": len(cf), "changed_functions": changed,
        "different_sections": contents, "different_relocation_sections": relocations,
        "scoped_register_emulation_passed": emu["match"], "unicorn_version": emu["unicorn_version"],
        "cms_verified": True, "device_writes": False, "kernel_acceptance_tested": False, "hardware_tested": False,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    if not passed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
