#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify a locally signed mem_buf copy against its unsigned source build."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from audit_offline_candidate import build_id, verify_signature

ROOT = Path(__file__).resolve().parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("unsigned", "signed", "certificate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    payload = verify_signature(a.signed, a.certificate)
    results = {}
    for tool in ("compare_all_function_symbols", "compare_module_runtime", "compare_module_metadata",
                 "compare_module_versions", "compare_module_kcfi"):
        cmd = [sys.executable, str(ROOT / "tools" / (tool + ".py")),
               "--stock", str(a.unsigned), "--candidate", str(a.signed)]
        if tool == "compare_module_kcfi":
            cmd.append("--typeids")
        d = json.loads(subprocess.check_output(cmd, text=True))
        if tool == "compare_module_metadata":
            ok = all(v["match"] for v in d["metadata"].values())
        elif tool == "compare_module_versions":
            ok = all(not d[k]["crc_differences"] and not d[k]["stock_only"] and not d[k]["candidate_only"]
                     for k in ("imports", "exports"))
        elif tool == "compare_module_kcfi":
            ok = not d["differences"] and not d["stock_only"] and not d["candidate_only"] and d["typeids"]["match"]
        else:
            ok = d["match"]
        results[tool] = bool(ok)
    results["build_id_preserved"] = build_id(a.unsigned) == build_id(a.signed)
    if not all(results.values()):
        raise SystemExit("Signed copy differs from the source build")
    print(json.dumps({"unsigned_sha256": sha(a.unsigned.read_bytes()),
                      "signed_sha256": sha(a.signed.read_bytes()),
                      "signed_payload_sha256": sha(payload),
                      "certificate_sha256": sha(a.certificate.read_bytes()),
                      "signature_verified": True, "build_id": build_id(a.signed),
                      "checks": results, "device_test": False}, indent=2))


if __name__ == "__main__":
    main()
