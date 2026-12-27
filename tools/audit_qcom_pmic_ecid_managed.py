#!/usr/bin/env python3
"""Audit the managed PMIC ECID candidate locally. Never accesses a device."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

from sign_sensor_candidate import split_signature

ROOT = Path(__file__).resolve().parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def versions(path):
    text = subprocess.check_output(["modprobe", "--show-modversions", str(path)], text=True)
    return {p[1]: p[0] for line in text.splitlines() if len(p := line.split()) == 2}


def build_id(path):
    text = subprocess.check_output(["readelf", "-n", str(path)], text=True)
    match = re.search(r"Build ID: ([0-9a-f]+)", text)
    if not match:
        raise ValueError("Missing build ID")
    return match.group(1)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "unsigned", "signed", "providers", "certificate"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    stock_record = json.loads((ROOT / "validation/qcom-pmic-ecid-candidate.json").read_text())
    if sha(a.stock.read_bytes()) != stock_record["stock_sha256"]:
        raise ValueError("Unexpected stock module")
    payload, signature = split_signature(a.signed.read_bytes())
    if not signature or payload != a.unsigned.read_bytes():
        raise ValueError("Signed payload differs from build")
    with tempfile.TemporaryDirectory() as directory:
        d = Path(directory)
        (d / "payload").write_bytes(payload)
        (d / "sig.der").write_bytes(signature)
        subprocess.run(["openssl", "cms", "-verify", "-binary", "-inform", "DER",
                        "-in", str(d / "sig.der"), "-content", str(d / "payload"),
                        "-certfile", str(a.certificate), "-nointern", "-CAfile",
                        str(a.certificate), "-purpose", "any", "-out", "/dev/null"], check=True)
    old, new = versions(a.stock), versions(a.unsigned)
    providers = {v[1]: v[0] for line in a.providers.read_text().splitlines()
                 if len(v := line.split()) >= 2}
    common = old.keys() & new.keys()
    if any(old[k] != new[k] for k in common) or any(providers.get(k) != v for k, v in new.items()):
        raise ValueError("Symbol version mismatch")
    subprocess.run(["python3", str(ROOT / "variants/managed/qcom-pmic-ecid/tests/run.py")],
                   check=True, stdout=subprocess.DEVNULL)
    print(json.dumps({
        "status": "MANAGED_OFFLINE_TESTED",
        "stock_sha256": sha(a.stock.read_bytes()),
        "stock_build_id": build_id(a.stock),
        "candidate_payload_sha256": sha(payload),
        "candidate_signed_sha256": sha(a.signed.read_bytes()),
        "candidate_build_id": build_id(a.unsigned),
        "certificate_pem_sha256": sha(a.certificate.read_bytes()),
        "source_sha256": sha((ROOT / "variants/managed/qcom-pmic-ecid/qcom-pmic-ecid.c").read_bytes()),
        "candidate_vermagic": subprocess.check_output(
            ["modinfo", "-F", "vermagic", str(a.unsigned)], text=True).strip(),
        "stock_imports": len(old), "candidate_imports": len(new),
        "matching_common_crcs": len(common), "candidate_provider_crcs_match": True,
        "removed_imports": sorted(old.keys() - new.keys()),
        "added_imports": sorted(new.keys() - old.keys()),
        "cms_verified": True, "host_lifecycle_tests_passed": True,
        "strict_stock_match": False, "kernel_acceptance_tested": False,
        "hardware_tested": False, "device_writes": False
    }, indent=2))


if __name__ == "__main__":
    main()
