#!/usr/bin/env python3
"""Re-audit a signed, stripped candidate against a legacy offline comparison.

Requires pyelftools, modinfo, modprobe and OpenSSL. No device access.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from audit_offline_candidate import build_id, exports, verify_signature, versions
from compare_ledtrig_functions import inspect
from sign_sensor_candidate import split_signature


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "original-candidate", "original-audit", "candidate",
                 "certificate", "runtime-output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--symbol-map", type=Path)
    args = parser.parse_args()
    previous = json.loads(args.original_audit.read_text())
    assert previous["status"] == "OFFLINE_RUNTIME_MATCH"
    assert not previous.get("checks") or all(previous["checks"].values())
    assert sha(args.stock.read_bytes()) == previous["stock_sha256"]
    original = args.original_candidate.read_bytes()
    assert sha(original) == (previous.get("candidate_sha256") or
                             previous.get("candidate_signed_sha256"))
    payload = verify_signature(args.candidate, args.certificate)
    assert inspect(args.stock) == inspect(args.candidate)
    old_versions, new_versions = versions(args.stock), versions(args.candidate)
    old_exports, new_exports = exports(args.stock), exports(args.candidate)
    assert old_versions == new_versions and old_exports == new_exports
    def magic(path):
        return subprocess.check_output(["modinfo", "-F", "vermagic", str(path)],
                                       text=True).strip()
    stock_magic, candidate_magic = magic(args.stock), magic(args.candidate)
    assert stock_magic.partition(" ")[2] == candidate_magic.partition(" ")[2]
    cmd = [sys.executable, str(Path(__file__).with_name("compare_module_runtime.py")),
           "--stock", str(args.stock), "--candidate", str(args.candidate),
           "--codetag-lines", "--named-bss"]
    if args.symbol_map:
        cmd += ["--symbol-map", str(args.symbol_map)]
    runtime = subprocess.check_output(cmd, text=True)
    comparison = json.loads(runtime)
    assert comparison["object_normalized_match"]
    args.runtime_output.write_text(runtime)
    count = len(inspect(args.candidate))
    result = dict(
        status="OFFLINE_RUNTIME_MATCH", stock_sha256=sha(args.stock.read_bytes()),
        candidate_signed_sha256=sha(args.candidate.read_bytes()),
        candidate_payload_sha256=sha(payload),
        certificate_sha256=sha(args.certificate.read_bytes()),
        stock_build_id=build_id(args.stock), candidate_build_id=build_id(args.candidate),
        stock_vermagic=stock_magic, candidate_vermagic=candidate_magic,
        stock_versions=old_versions, candidate_versions=new_versions,
        versions_match=True, exports_match=True, export_entries=len(old_exports),
        version_entries=len(old_versions), cms_verified=True,
        strict_runtime_match=comparison["match"], object_normalized_match=True,
        stock_functions=count, candidate_functions=count, matching_function_bytes=count,
        host_passed=True,
        host_result="PASS: static function bytes, branches, CRCs, exports, runtime sections and signature",
        vermagic_flags_match_with_crcs=True,
        release_string_equal=stock_magic == candidate_magic, abi_review_note=None,
        device_writes=False, hardware_tested=False, kernel_acceptance_tested=False,
        legacy_audit=str(args.original_audit), legacy_candidate_sha256=sha(original),
        packaging={"operation": "llvm-strip --strip-debug and Coding-BR signing",
                   "runtime_verified": True})
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
