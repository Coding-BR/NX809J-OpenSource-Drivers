#!/usr/bin/env python3
"""Audit local stm_heartbeat modules and verify the candidate's CMS signature."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from sign_sensor_candidate import split_signature


def sha(data):
    return hashlib.sha256(data).hexdigest()


def command(*args):
    return subprocess.check_output(args, text=True).strip()


def versions(path):
    return dict((name, crc) for crc, name in
                (line.split() for line in command("modprobe", "--show-modversions", str(path)).splitlines()))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "certificate", "arm64-result"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = versions(a.stock), versions(a.candidate)
    payload, signature = split_signature(a.candidate.read_bytes())
    if not signature:
        raise SystemExit("Candidate has no appended signature")
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "payload").write_bytes(payload)
        (d / "signature").write_bytes(signature)
        subprocess.run(["openssl", "cms", "-verify", "-binary", "-inform", "DER",
                        "-in", str(d / "signature"), "-content", str(d / "payload"),
                        "-certfile", str(a.certificate), "-nointern", "-CAfile",
                        str(a.certificate), "-purpose", "any", "-out", "/dev/null"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    arm = json.loads(a.arm64_result.read_text())
    stock_depends = command("modinfo", "-F", "depends", str(a.stock))
    candidate_depends = command("modinfo", "-F", "depends", str(a.candidate))
    report = {
        "stock_sha256": sha(a.stock.read_bytes()),
        "candidate_signed_sha256": sha(a.candidate.read_bytes()),
        "candidate_payload_sha256": sha(payload),
        "certificate_sha256": command("openssl", "x509", "-in", str(a.certificate),
                                      "-noout", "-fingerprint", "-sha256").split("=")[-1],
        "candidate_signer": command("modinfo", "-F", "signer", str(a.candidate)),
        "candidate_version": command("modinfo", "-F", "version", str(a.candidate)),
        "stock_vermagic": command("modinfo", "-F", "vermagic", str(a.stock)),
        "candidate_vermagic": command("modinfo", "-F", "vermagic", str(a.candidate)),
        "stock_versions": stock, "candidate_versions": candidate,
        "stock_depends": stock_depends,
        "candidate_depends": candidate_depends,
        "versions_match": stock == candidate,
        "cms_verified_locally": True,
        "arm64_simulation_match": arm["match"],
        "arm64_cases": len(arm["cases"]),
        "device_installation_checked_by_audit": False,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    if not report["versions_match"] or not report["arm64_simulation_match"] or stock_depends != "stm_core" or candidate_depends != "stm_core":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
