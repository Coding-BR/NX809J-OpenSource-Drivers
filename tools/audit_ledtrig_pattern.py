#!/usr/bin/env python3
"""Audit a locally signed ledtrig-pattern candidate without accessing the phone."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import subprocess
import tempfile
from sign_sensor_candidate import split_signature

def run(*args):
    return subprocess.check_output(args, text=True).strip()

def sha(data):
    return hashlib.sha256(data).hexdigest()

def versions(path):
    return {name: crc for crc, name in
            (line.split() for line in run("modprobe", "--show-modversions", str(path)).splitlines())}

def build_id(path):
    match = re.search(r"Build ID:\s*([0-9a-f]+)", run("readelf", "-n", str(path)))
    if not match:
        raise ValueError("Missing ELF build ID")
    return match.group(1)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("stock", "candidate", "certificate", "elf-result", "host-result"):
        p.add_argument("--" + field, required=True, type=Path)
    p.add_argument("--normalized-result", type=Path)
    a = p.parse_args()
    payload, sig = split_signature(a.candidate.read_bytes())
    if not sig:
        raise SystemExit("Missing signature")
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "payload").write_bytes(payload)
        (d / "sig").write_bytes(sig)
        subprocess.run(["openssl", "cms", "-verify", "-binary", "-inform", "DER",
                        "-in", str(d / "sig"), "-content", str(d / "payload"),
                        "-certfile", str(a.certificate), "-nointern", "-CAfile",
                        str(a.certificate), "-purpose", "any", "-out", "/dev/null"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    stock, candidate = versions(a.stock), versions(a.candidate)
    elf = json.loads(a.elf_result.read_text())
    host = a.host_result.read_text().strip()
    report = {
        "stock_sha256": sha(a.stock.read_bytes()),
        "candidate_signed_sha256": sha(a.candidate.read_bytes()),
        "candidate_payload_sha256": sha(payload),
        "certificate_pem_sha256": sha(a.certificate.read_bytes()),
        "stock_build_id": build_id(a.stock), "candidate_build_id": build_id(a.candidate),
        "candidate_version": run("modinfo", "-F", "version", str(a.candidate)),
        "stock_vermagic": run("modinfo", "-F", "vermagic", str(a.stock)),
        "candidate_vermagic": run("modinfo", "-F", "vermagic", str(a.candidate)),
        "stock_versions": stock, "candidate_versions": candidate,
        "versions_match": stock == candidate, "cms_verified": True,
        "elf_match": elf["match"], "elf_sections": elf["sections"],
        "host_result": host, "device_installation_checked_by_audit": False,
    }
    if a.normalized_result:
        normalized = json.loads(a.normalized_result.read_text())
        if (normalized["stock_sha256"] != report["stock_sha256"] or
                normalized["candidate_sha256"] != report["candidate_signed_sha256"]):
            raise ValueError("Normalized comparison refers to different artifacts")
        report["normalized_elf_match"] = normalized["match"]
    print(json.dumps(report, indent=2, sort_keys=True))
    if stock != candidate or host != "ledtrig_pattern: 11 host scenarios passed":
        raise SystemExit(1)

if __name__ == "__main__":
    main()
