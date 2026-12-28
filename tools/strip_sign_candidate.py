#!/usr/bin/env python3
"""Remove debug information, re-sign, and verify an existing local candidate.

Requires pyelftools and the kernel sign-file utility. Does not access the device.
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
    for name in ("audit", "candidate", "certificate", "key", "sign-file",
                 "llvm-strip", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    audit = json.loads(args.audit.read_text())
    original = args.candidate.read_bytes()
    payload = verify_signature(args.candidate, args.certificate)
    assert sha(original) == audit["candidate_signed_sha256"]
    assert sha(payload) == audit["candidate_payload_sha256"]
    assert sha(args.certificate.read_bytes()) == audit["certificate_sha256"]
    args.output.mkdir(parents=True, exist_ok=False)
    raw, stripped, signed = (args.output / n for n in ("original.ko", "stripped.ko", "signed.ko"))
    raw.write_bytes(payload)
    subprocess.run([str(args.llvm_strip), "--strip-debug", "-o", str(stripped), str(raw)], check=True)
    subprocess.run([sys.executable, str(Path(__file__).with_name("sign_sensor_candidate.py")),
                    "--input", str(stripped), "--output", str(signed), "--key", str(args.key),
                    "--cert", str(args.certificate), "--sign-file", str(args.sign_file)], check=True)
    new_payload = verify_signature(signed, args.certificate)
    runtime = subprocess.check_output([
        sys.executable, str(Path(__file__).with_name("compare_module_runtime.py")),
        "--stock", str(args.candidate), "--candidate", str(signed)], text=True)
    comparison = json.loads(runtime)
    assert comparison["match"] and comparison["object_normalized_match"]
    assert inspect(args.candidate) == inspect(signed)
    assert versions(args.candidate) == versions(signed)
    assert exports(args.candidate) == exports(signed)
    assert build_id(args.candidate) == build_id(signed) == audit["candidate_build_id"]
    for field in ("name", "vermagic", "depends", "version", "license", "alias", "firmware", "parm"):
        def info(path):
            return subprocess.check_output(["modinfo", "-F", field, str(path)])
        assert info(args.candidate) == info(signed), field
    derived = dict(audit)
    derived["candidate_signed_sha256"] = sha(signed.read_bytes())
    derived["candidate_payload_sha256"] = sha(new_payload)
    derived["packaging"] = {
        "operation": "llvm-strip --strip-debug before signing",
        "original_signed_sha256": sha(original),
        "runtime_sections_and_relocations_unchanged": True,
        "function_bytes_and_branches_unchanged": True,
        "original_audit": args.audit.name.replace("-candidate.json", "-unstripped-candidate.json"),
    }
    (args.output / "audit.json").write_text(json.dumps(derived, indent=2, sort_keys=True) + "\n")
    (args.output / "strip-runtime.json").write_text(runtime)
    raw.unlink()
    stripped.unlink()
    print(signed)


if __name__ == "__main__":
    main()
